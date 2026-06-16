import argparse
import statistics
import subprocess
import time

import rclpy
from autonomy_interfaces.msg import (
    MissionEvent,
    MissionStatus,
    PositionSetpoint,
    SafetyDirective,
    SafetyStatus,
    VehicleState,
)
from autonomy_interfaces.srv import (
    MissionCommand,
    SetControlMode,
    VehicleCommand as VehicleCommandSrv,
)
from diagnostic_msgs.msg import DiagnosticArray
from px4_msgs.msg import TrajectorySetpoint, VehicleCommand
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)


STATE_QOS = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
)
PX4_QOS = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
)


class SitlProbe(Node):
    def __init__(self):
        super().__init__("system_sitl_probe")
        self.mission = None
        self.vehicle = None
        self.safety = None
        self.diagnostics = None
        self.events = []
        self.setpoints = []
        self.trajectory_times = []
        self.commands = []
        self.command_times = []
        self.vehicle_times = []
        self.mission_times = []
        self.safety_times = []
        self.diagnostic_times = []
        self.create_subscription(
            MissionStatus, "/mission/status", self._mission_cb, STATE_QOS
        )
        self.create_subscription(
            VehicleState, "/vehicle/state", self._vehicle_cb, STATE_QOS
        )
        self.create_subscription(
            SafetyStatus, "/safety/status", self._safety_cb, STATE_QOS
        )
        self.create_subscription(
            MissionEvent, "/mission/events", self.events.append, 50
        )
        self.create_subscription(
            PositionSetpoint,
            "/vehicle/position_setpoint",
            self.setpoints.append,
            10,
        )
        self.create_subscription(
            DiagnosticArray,
            "/telemetry/diagnostics",
            self._diagnostics_cb,
            10,
        )
        self.create_subscription(
            TrajectorySetpoint,
            "/fmu/in/trajectory_setpoint",
            self._trajectory_cb,
            PX4_QOS,
        )
        self.create_subscription(
            VehicleCommand,
            "/fmu/in/vehicle_command",
            self._command_cb,
            PX4_QOS,
        )
        self.directive_pub = self.create_publisher(
            SafetyDirective, "/safety/directive", STATE_QOS
        )
        self.setpoint_pub = self.create_publisher(
            PositionSetpoint, "/vehicle/position_setpoint", 1
        )

    def wait_for(self, predicate, timeout, description):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.1)
            if predicate():
                return
        raise RuntimeError(f"Timed out waiting for {description}")

    def wait_state(self, state, timeout=120.0):
        self.wait_for(
            lambda: self.mission is not None and self.mission.state == state,
            timeout,
            f"mission state {state}",
        )

    def wait_ready(self):
        self.wait_state(MissionStatus.READY, timeout=90.0)

    def start(self, reason):
        response = self.call_mission("start", reason)
        if not response.accepted:
            raise RuntimeError(f"Mission start rejected: {response.message}")

    def call_mission(self, command, reason):
        client = self.create_client(
            MissionCommand, f"/mission/{command}"
        )
        if not client.wait_for_service(timeout_sec=10.0):
            raise RuntimeError(f"mission/{command} unavailable")
        request = MissionCommand.Request()
        request.reason = reason
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)
        if not future.done():
            raise RuntimeError(f"mission/{command} timed out")
        return future.result()

    def call_vehicle(self, command, reason):
        client = self.create_client(
            VehicleCommandSrv, f"/vehicle/{command}"
        )
        if not client.wait_for_service(timeout_sec=10.0):
            raise RuntimeError(f"vehicle/{command} unavailable")
        request = VehicleCommandSrv.Request()
        request.reason = reason
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)
        if not future.done():
            raise RuntimeError(f"vehicle/{command} timed out")
        return future.result()

    def scenario_baseline(self):
        self.wait_ready()
        self.start("automated_baseline")
        observed = []
        wanted = {
            MissionStatus.ARMING,
            MissionStatus.TAKEOFF,
            MissionStatus.WAYPOINT_MISSION,
            MissionStatus.LANDING,
            MissionStatus.DISARMING,
            MissionStatus.COMPLETE,
        }
        self.wait_for(
            lambda: self._collect_states(observed, wanted),
            240.0,
            "complete waypoint mission",
        )
        if not wanted.issubset(observed):
            raise RuntimeError(f"Missing mission states: {wanted - set(observed)}")
        waypoint_events = [
            event for event in self.events
            if event.event_type == "waypoint_reached"
        ]
        if self.mission and len(waypoint_events) != self.mission.waypoint_count:
            raise RuntimeError(
                "Waypoint event count does not match configured mission"
            )

    def scenario_pause_resume_abort(self):
        self.wait_ready()
        self.start("automated_pause_resume")
        self.wait_state(MissionStatus.WAYPOINT_MISSION)
        waypoint = self.mission.current_waypoint_index
        response = self.call_mission("pause", "automated_pause")
        if not response.accepted:
            raise RuntimeError(response.message)
        self.wait_state(MissionStatus.PAUSED)
        position = self._position()
        self._spin_for(2.0)
        if self._distance(position, self._position()) > 0.75:
            raise RuntimeError("Vehicle did not hold position while paused")
        response = self.call_mission("resume", "automated_resume")
        if not response.accepted:
            raise RuntimeError(response.message)
        self.wait_state(MissionStatus.WAYPOINT_MISSION)
        if self.mission.current_waypoint_index != waypoint:
            raise RuntimeError("Resume did not continue the same waypoint")
        response = self.call_mission("abort", "automated_abort")
        if not response.accepted:
            raise RuntimeError(response.message)
        self.wait_state(MissionStatus.FAILSAFE)
        self.wait_for(
            lambda: self.vehicle is not None and self.vehicle.landed,
            90.0,
            "landing after abort",
        )

    def scenario_mission_failure(self):
        self.wait_ready()
        self.start("automated_mission_failure")
        self.wait_state(MissionStatus.WAYPOINT_MISSION)
        kill_time = time.monotonic()
        self._kill_process("mission_manager_node")
        self.wait_for(
            self._has_land_command,
            6.0,
            "land command after mission manager termination",
        )
        land_time = self._first_land_time_after(kill_time)
        elapsed = land_time - kill_time
        if not 2.0 <= elapsed <= 3.5:
            raise RuntimeError(
                f"Hold-then-land timing was {elapsed:.3f}s, expected 2.0-3.5s"
            )
        self._publish_setpoint()
        response = self._call_offboard()
        if response.accepted and not self.vehicle.landed:
            raise RuntimeError("Fresh setpoint cancelled the landing latch")

    def scenario_safety_failure(self):
        self.wait_ready()
        self.start("automated_safety_failure")
        self.wait_state(MissionStatus.WAYPOINT_MISSION)
        self._kill_process("safety_manager")
        self.wait_state(MissionStatus.FAILSAFE, timeout=5.0)
        self.wait_for(
            self._has_land_command,
            5.0,
            "land command after safety manager termination",
        )

    def scenario_direct_land(self):
        self.wait_ready()
        self.start("automated_direct_land")
        self.wait_state(MissionStatus.WAYPOINT_MISSION)
        msg = SafetyDirective()
        msg.action = SafetyDirective.LAND
        msg.severity = SafetyDirective.CRITICAL
        msg.reason = "automated_direct_land"
        self.directive_pub.publish(msg)
        self.wait_for(
            self._has_land_command, 5.0, "direct bridge land command"
        )

    def scenario_observer_failures(self):
        self.wait_ready()
        self.start("automated_observer_failures")
        self.wait_state(MissionStatus.WAYPOINT_MISSION)
        self._kill_process("telemetry_node")
        self._kill_process("visualization_node")
        self.wait_state(MissionStatus.COMPLETE, timeout=240.0)

    def scenario_prepare_active(self):
        self.wait_ready()
        self.start("automated_failure_setup")
        self.wait_state(MissionStatus.WAYPOINT_MISSION)

    def scenario_telemetry_loss(self):
        self.wait_for(
            lambda: self.vehicle is not None and not self.vehicle.connected,
            5.0,
            "vehicle disconnection",
        )
        self.wait_for(
            lambda: self.safety is not None
            and self.safety.severity == SafetyStatus.CRITICAL,
            5.0,
            "critical safety status",
        )
        self.wait_state(MissionStatus.FAILSAFE, timeout=5.0)
        response = self.call_vehicle("arm", "disconnected_rejection")
        if response.accepted:
            raise RuntimeError("Vehicle command accepted while disconnected")

    def scenario_rates_qos(self):
        self.wait_ready()
        self._spin_for(5.0)
        self._assert_rate(self.vehicle_times, 8.0, 12.0, "vehicle/state")
        self._assert_rate(
            self.mission_times,
            1.5,
            2.5,
            "mission/status",
            ignore_intervals_below=0.2,
        )
        self._assert_rate(self.safety_times, 1.5, 2.5, "safety/status")
        self._assert_rate(
            self.diagnostic_times, 0.7, 1.3, "telemetry/diagnostics"
        )
        self._assert_transient_local("/vehicle/state")
        self._assert_transient_local("/mission/status")
        self._assert_transient_local("/safety/status")
        if self.diagnostics is None:
            raise RuntimeError("No telemetry diagnostics received")

    def _collect_states(self, observed, wanted):
        if self.mission is not None:
            observed.append(self.mission.state)
        return wanted.issubset(observed)

    def _spin_for(self, duration):
        deadline = time.monotonic() + duration
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.1)

    def _kill_process(self, pattern):
        result = subprocess.run(
            ["pkill", "-TERM", "-f", pattern],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode not in (0, 143):
            raise RuntimeError(
                f"Could not terminate {pattern}: {result.stderr.strip()}"
            )

    def _call_offboard(self):
        client = self.create_client(
            SetControlMode, "/vehicle/set_control_mode"
        )
        if not client.wait_for_service(timeout_sec=5.0):
            raise RuntimeError("vehicle/set_control_mode unavailable")
        request = SetControlMode.Request()
        request.mode = SetControlMode.Request.OFFBOARD_POSITION
        request.reason = "landing_latch_test"
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)
        if not future.done():
            raise RuntimeError("Offboard request timed out")
        return future.result()

    def _publish_setpoint(self):
        msg = PositionSetpoint()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "local_ned"
        msg.position.x, msg.position.y, msg.position.z = self._position()
        self.setpoint_pub.publish(msg)
        self._spin_for(0.2)

    def _position(self):
        if self.vehicle is None:
            return (0.0, 0.0, 0.0)
        return (
            self.vehicle.position.x,
            self.vehicle.position.y,
            self.vehicle.position.z,
        )

    @staticmethod
    def _distance(left, right):
        return sum((a - b) ** 2 for a, b in zip(left, right)) ** 0.5

    def _has_land_command(self):
        return any(
            command.command == VehicleCommand.VEHICLE_CMD_NAV_LAND
            for command in self.commands
        )

    def _first_land_time_after(self, timestamp):
        for command, received_at in zip(self.commands, self.command_times):
            if (
                received_at >= timestamp
                and command.command == VehicleCommand.VEHICLE_CMD_NAV_LAND
            ):
                return received_at
        raise RuntimeError("Land command timestamp was not recorded")

    def _assert_rate(
        self,
        samples,
        minimum,
        maximum,
        topic,
        ignore_intervals_below=0.0,
    ):
        recent = samples[-30:]
        if len(recent) < 4:
            raise RuntimeError(f"Not enough samples for {topic}")
        intervals = [
            right - left
            for left, right in zip(recent, recent[1:])
            if right - left >= ignore_intervals_below
        ]
        if len(intervals) < 3:
            raise RuntimeError(f"Not enough steady-state samples for {topic}")
        rate = 1.0 / statistics.median(intervals)
        if not minimum <= rate <= maximum:
            raise RuntimeError(
                f"{topic} measured {rate:.2f} Hz, expected "
                f"{minimum:.1f}-{maximum:.1f} Hz"
            )

    def _assert_transient_local(self, topic):
        infos = self.get_publishers_info_by_topic(topic)
        if not infos:
            raise RuntimeError(f"No publisher for {topic}")
        for info in infos:
            qos = info.qos_profile
            if (
                qos.reliability != ReliabilityPolicy.RELIABLE
                or qos.durability != DurabilityPolicy.TRANSIENT_LOCAL
            ):
                raise RuntimeError(f"Unexpected QoS for {topic}: {qos}")
            if (
                qos.history != HistoryPolicy.UNKNOWN
                and (
                    qos.history != HistoryPolicy.KEEP_LAST
                    or qos.depth != 1
                )
            ):
                raise RuntimeError(f"Unexpected QoS history for {topic}: {qos}")

    def _mission_cb(self, msg):
        self.mission = msg
        self.mission_times.append(time.monotonic())

    def _vehicle_cb(self, msg):
        self.vehicle = msg
        self.vehicle_times.append(time.monotonic())

    def _safety_cb(self, msg):
        self.safety = msg
        self.safety_times.append(time.monotonic())

    def _diagnostics_cb(self, msg):
        self.diagnostics = msg
        self.diagnostic_times.append(time.monotonic())

    def _trajectory_cb(self, msg):
        del msg
        self.trajectory_times.append(time.monotonic())

    def _command_cb(self, msg):
        self.commands.append(msg)
        self.command_times.append(time.monotonic())


SCENARIOS = {
    "wait_ready": SitlProbe.wait_ready,
    "baseline": SitlProbe.scenario_baseline,
    "pause_resume_abort": SitlProbe.scenario_pause_resume_abort,
    "mission_failure": SitlProbe.scenario_mission_failure,
    "safety_failure": SitlProbe.scenario_safety_failure,
    "direct_land": SitlProbe.scenario_direct_land,
    "observer_failures": SitlProbe.scenario_observer_failures,
    "prepare_active": SitlProbe.scenario_prepare_active,
    "telemetry_loss": SitlProbe.scenario_telemetry_loss,
    "rates_qos": SitlProbe.scenario_rates_qos,
}


def main(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", choices=sorted(SCENARIOS))
    parsed, ros_args = parser.parse_known_args(args=args)
    rclpy.init(args=ros_args)
    node = SitlProbe()
    try:
        SCENARIOS[parsed.scenario](node)
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
