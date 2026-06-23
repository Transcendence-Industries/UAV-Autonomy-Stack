import math
import time
from enum import IntEnum
from pathlib import Path
from typing import Optional

import rclpy
import yaml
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
    VehicleCommand,
)
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)

from mission_manager.mission_policy import (
    abort_target,
    ready_to_fly,
    ready_to_start,
    takeoff_target,
)


class MissionState(IntEnum):
    IDLE = MissionStatus.IDLE
    WAITING_FOR_VEHICLE = MissionStatus.WAITING_FOR_VEHICLE
    READY = MissionStatus.READY
    ARMING = MissionStatus.ARMING
    TAKEOFF = MissionStatus.TAKEOFF
    WAYPOINT_MISSION = MissionStatus.WAYPOINT_MISSION
    PAUSED = MissionStatus.PAUSED
    LANDING = MissionStatus.LANDING
    DISARMING = MissionStatus.DISARMING
    COMPLETE = MissionStatus.COMPLETE
    FAILSAFE = MissionStatus.FAILSAFE
    RETURN_HOME = MissionStatus.RETURN_HOME


class MissionManager(Node):
    ACTIVE_STATES = {
        MissionState.ARMING,
        MissionState.TAKEOFF,
        MissionState.WAYPOINT_MISSION,
        MissionState.PAUSED,
        MissionState.LANDING,
        MissionState.DISARMING,
        MissionState.FAILSAFE,
        MissionState.RETURN_HOME,
    }

    def __init__(self):
        super().__init__("mission_manager")
        self.declare_parameter("mission_config", "")
        self.declare_parameter("vehicle_state_timeout_sec", 0.5)
        self.declare_parameter("safety_status_timeout_sec", 1.0)
        self.declare_parameter("safety_startup_grace_sec", 2.0)

        self.vehicle_state_timeout_sec = float(
            self.get_parameter("vehicle_state_timeout_sec").value
        )
        self.safety_status_timeout_sec = float(
            self.get_parameter("safety_status_timeout_sec").value
        )
        self.safety_startup_grace_sec = float(
            self.get_parameter("safety_startup_grace_sec").value
        )
        self.started_at = time.monotonic()

        config_path = self.get_parameter("mission_config").value
        self.config = self._load_config(config_path)
        mission_cfg = self.config["mission"]
        self.takeoff_altitude = float(mission_cfg["takeoff_altitude"])
        self.waypoints = [tuple(float(value) for value in wp)
                          for wp in mission_cfg["waypoints"]]
        self.acceptance_radius = float(
            mission_cfg["waypoint_acceptance_radius"]
        )
        self.state_timeout_sec = float(mission_cfg["state_timeout_sec"])
        self.land_after_mission = bool(mission_cfg["land_after_mission"])
        self.abort_action = mission_cfg.get("abort_action", "land")
        self._validate_config()

        self.state = MissionState.IDLE
        self.state_reason = "initialized"
        self.state_started_at = time.monotonic()
        self.current_waypoint_index = 0
        self.takeoff_origin: Optional[tuple[float, float]] = None
        self.home_position: Optional[tuple[float, float, float]] = None
        self.pause_position: Optional[tuple[float, float, float]] = None
        self.vehicle_state: Optional[VehicleState] = None
        self.safety_status: Optional[SafetyStatus] = None
        self.safety_directive: Optional[SafetyDirective] = None
        self.last_vehicle_state_time: Optional[float] = None
        self.last_safety_status_time: Optional[float] = None
        self.last_safety_directive_time: Optional[float] = None
        self.last_service_request = {}

        state_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        self.status_pub = self.create_publisher(
            MissionStatus, "mission/status", state_qos
        )
        self.event_pub = self.create_publisher(
            MissionEvent, "mission/events", 50
        )
        self.setpoint_pub = self.create_publisher(
            PositionSetpoint, "vehicle/position_setpoint", 1
        )
        self.create_subscription(
            VehicleState, "vehicle/state", self._vehicle_state_cb, state_qos
        )
        self.create_subscription(
            SafetyStatus, "safety/status", self._safety_status_cb, state_qos
        )
        self.create_subscription(
            SafetyDirective,
            "safety/directive",
            self._safety_directive_cb,
            state_qos,
        )

        self.arm_client = self.create_client(VehicleCommand, "vehicle/arm")
        self.disarm_client = self.create_client(VehicleCommand, "vehicle/disarm")
        self.land_client = self.create_client(VehicleCommand, "vehicle/land")
        self.mode_client = self.create_client(
            SetControlMode, "vehicle/set_control_mode"
        )

        self.create_service(
            MissionCommand, "mission/start", self._handle_start
        )
        self.create_service(
            MissionCommand, "mission/pause", self._handle_pause
        )
        self.create_service(
            MissionCommand, "mission/resume", self._handle_resume
        )
        self.create_service(
            MissionCommand, "mission/abort", self._handle_abort
        )
        self.create_timer(0.1, self._control_loop)
        self.create_timer(0.5, self._publish_status)
        self.get_logger().info("Mission manager initialized")

    def _control_loop(self):
        now = time.monotonic()

        if self.state == MissionState.IDLE:
            self._transition(MissionState.WAITING_FOR_VEHICLE, "startup")
            return

        self._apply_safety_directive(now)

        if self.state in self.ACTIVE_STATES and self._active_safety_failure(now):
            self._transition(MissionState.FAILSAFE, "critical_safety_state")

        if (
            self.state in self.ACTIVE_STATES
            and self.state not in {
                MissionState.PAUSED,
                MissionState.FAILSAFE,
            }
            and now - self.state_started_at > self.state_timeout_sec
        ):
            self._transition(MissionState.FAILSAFE, "state_timeout")

        if self.state == MissionState.WAITING_FOR_VEHICLE:
            if self._ready_to_start(now):
                self._transition(MissionState.READY, "vehicle_and_safety_ready")
        elif self.state == MissionState.READY:
            if not self._ready_to_start(now):
                self._transition(
                    MissionState.WAITING_FOR_VEHICLE,
                    "readiness_lost",
                )
        elif self.state == MissionState.ARMING:
            self._publish_takeoff_setpoint()
            self._request_mode()
            self._request_vehicle(self.arm_client, "arm", "mission start")
            if self.vehicle_state and self.vehicle_state.armed:
                self._transition(MissionState.TAKEOFF, "vehicle_armed")
        elif self.state == MissionState.TAKEOFF:
            self._publish_takeoff_setpoint()
            if self._reached_takeoff_altitude():
                self._transition(
                    MissionState.WAYPOINT_MISSION,
                    "takeoff_altitude_reached",
                )
        elif self.state == MissionState.WAYPOINT_MISSION:
            self._execute_waypoint_mission()
        elif self.state == MissionState.PAUSED:
            if self.pause_position:
                self._publish_setpoint(self.pause_position)
        elif self.state == MissionState.RETURN_HOME:
            self._execute_return_home()
        elif self.state == MissionState.LANDING:
            self._request_vehicle(self.land_client, "land", "mission landing")
            if self.vehicle_state and self.vehicle_state.landed:
                self._transition(MissionState.DISARMING, "vehicle_landed")
        elif self.state == MissionState.DISARMING:
            self._request_vehicle(
                self.disarm_client, "disarm", "mission complete"
            )
            if self.vehicle_state and not self.vehicle_state.armed:
                self._transition(MissionState.COMPLETE, "vehicle_disarmed")
        elif self.state == MissionState.FAILSAFE:
            self._request_vehicle(
                self.land_client, "failsafe_land", "mission failsafe"
            )

    def _execute_waypoint_mission(self):
        if self.current_waypoint_index >= len(self.waypoints):
            next_state = (
                MissionState.LANDING
                if self.land_after_mission
                else MissionState.COMPLETE
            )
            self._transition(next_state, "waypoint_plan_complete")
            return

        waypoint = self.waypoints[self.current_waypoint_index]
        self._publish_setpoint(waypoint)
        if self._distance_to(waypoint) <= self.acceptance_radius:
            self.current_waypoint_index += 1
            self._publish_event(
                MissionEvent.INFO,
                "waypoint_reached",
                self.state.name,
                self.state.name,
                f"waypoint_{self.current_waypoint_index - 1}",
            )

    def _handle_start(self, request, response):
        now = time.monotonic()
        if self.state not in {MissionState.READY, MissionState.COMPLETE}:
            return self._mission_reject(response, "Mission is not ready")
        if not self._ready_to_start(now):
            return self._mission_reject(
                response, "Vehicle or safety state is not ready"
            )

        target = takeoff_target(self.vehicle_state, self.takeoff_altitude)
        if target is None:
            return self._mission_reject(
                response, "Valid local position is required"
            )
        self.takeoff_origin = (target[0], target[1])
        self.home_position = (target[0], target[1], 0.0)
        self.pause_position = None
        self.current_waypoint_index = 0
        self._transition(
            MissionState.ARMING, request.reason or "start_requested"
        )
        return self._mission_accept(response, "Mission start accepted")

    def _handle_pause(self, request, response):
        if self.state != MissionState.WAYPOINT_MISSION:
            return self._mission_reject(response, "Mission is not pausable")
        position = self._vehicle_position()
        if position is None:
            return self._mission_reject(
                response, "Valid local position is required"
            )
        self.pause_position = position
        self._transition(
            MissionState.PAUSED, request.reason or "pause_requested"
        )
        return self._mission_accept(response, "Mission paused")

    def _handle_resume(self, request, response):
        if self.state != MissionState.PAUSED:
            return self._mission_reject(response, "Mission is not resumable")
        if not self._ready_to_fly(time.monotonic()):
            return self._mission_reject(response, "Safety state prevents resume")
        self.pause_position = None
        self._transition(
            MissionState.WAYPOINT_MISSION,
            request.reason or "resume_requested",
        )
        return self._mission_accept(response, "Mission resumed")

    def _handle_abort(self, request, response):
        if self.state not in self.ACTIVE_STATES - {MissionState.FAILSAFE}:
            return self._mission_reject(response, "Mission is not abortable")
        target = abort_target(
            self.abort_action,
            return_home_available=self._return_home_available(),
        )
        if target == "return_home":
            self._transition(
                MissionState.RETURN_HOME,
                request.reason or "abort_requested",
            )
        elif target == "unavailable":
            return self._mission_reject(
                response, "Return-home is not available"
            )
        else:
            self._transition(
                MissionState.FAILSAFE, request.reason or "abort_requested"
            )
        return self._mission_accept(response, "Mission abort accepted")

    def _transition(self, new_state, reason):
        if self.state == new_state:
            return
        old_state = self.state
        self.state = new_state
        self.state_reason = reason
        self.state_started_at = time.monotonic()
        severity = (
            MissionEvent.ERROR
            if new_state == MissionState.FAILSAFE
            else MissionEvent.INFO
        )
        self._publish_event(
            severity,
            "state_transition",
            old_state.name,
            new_state.name,
            reason,
        )
        self.get_logger().info(
            f"Transition: {old_state.name} -> {new_state.name} ({reason})"
        )
        self._publish_status()

    def _publish_takeoff_setpoint(self):
        if self.takeoff_origin is None:
            return
        self._publish_setpoint(
            (
                self.takeoff_origin[0],
                self.takeoff_origin[1],
                -abs(self.takeoff_altitude),
            )
        )

    def _execute_return_home(self):
        if not self._return_home_available():
            self._transition(MissionState.FAILSAFE, "return_home_unavailable")
            return
        target = (
            self.home_position[0],
            self.home_position[1],
            -abs(self.takeoff_altitude),
        )
        self._publish_setpoint(target)
        if self._distance_to(target) <= self.acceptance_radius:
            self._transition(MissionState.LANDING, "home_reached")

    def _publish_setpoint(self, position):
        msg = PositionSetpoint()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "local_ned"
        msg.position.x, msg.position.y, msg.position.z = position
        msg.yaw = math.nan
        msg.yaw_valid = False
        self.setpoint_pub.publish(msg)

    def _publish_status(self):
        msg = MissionStatus()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.state = int(self.state)
        msg.state_name = self.state.name
        msg.state_reason = self.state_reason
        msg.current_waypoint_index = self.current_waypoint_index
        msg.waypoint_count = len(self.waypoints)
        msg.home_position_valid = self.home_position is not None
        if self.home_position is not None:
            (
                msg.home_position.x,
                msg.home_position.y,
                msg.home_position.z,
            ) = self.home_position
        msg.startable = self.state in {
            MissionState.READY,
            MissionState.COMPLETE,
        } and self._ready_to_start(time.monotonic())
        msg.pausable = self.state == MissionState.WAYPOINT_MISSION
        msg.resumable = (
            self.state == MissionState.PAUSED
            and self._ready_to_fly(time.monotonic())
        )
        msg.abortable = (
            self.state in self.ACTIVE_STATES
            and self.state != MissionState.FAILSAFE
        )
        self.status_pub.publish(msg)

    def _publish_event(
        self, severity, event_type, from_state, to_state, reason
    ):
        msg = MissionEvent()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.severity = severity
        msg.event_type = event_type
        msg.from_state = from_state
        msg.to_state = to_state
        msg.reason = reason
        self.event_pub.publish(msg)

    def _request_mode(self):
        if not self.mode_client.service_is_ready():
            return
        if self._rate_limited("mode", 1.0):
            return
        request = SetControlMode.Request()
        request.mode = SetControlMode.Request.OFFBOARD_POSITION
        request.reason = "mission active"
        self.mode_client.call_async(request)

    def _request_vehicle(self, client, key, reason):
        if not client.service_is_ready() or self._rate_limited(key, 1.0):
            return
        request = VehicleCommand.Request()
        request.reason = reason
        client.call_async(request)

    def _ready_to_start(self, now):
        return ready_to_start(
            self.vehicle_state,
            self._vehicle_state_fresh(now),
            self.safety_status,
            self._safety_status_fresh(now),
        )

    def _ready_to_fly(self, now):
        return ready_to_fly(
            self.vehicle_state,
            self._vehicle_state_fresh(now),
            self.safety_status,
            self._safety_status_fresh(now),
        )

    def _apply_safety_directive(self, now):
        if (
            self.state not in self.ACTIVE_STATES
            or self.state == MissionState.FAILSAFE
            or not self._safety_directive_fresh(now)
        ):
            return
        if self.safety_directive.action == SafetyDirective.LAND:
            self._transition(MissionState.FAILSAFE, "safety_land_directive")
        elif (
            self.safety_directive.action == SafetyDirective.RETURN_HOME
            and self.state != MissionState.RETURN_HOME
        ):
            if self._return_home_available():
                self._transition(
                    MissionState.RETURN_HOME,
                    "safety_return_home_directive",
                )
            else:
                self._transition(
                    MissionState.FAILSAFE,
                    "return_home_unavailable",
                )

    def _active_safety_failure(self, now):
        if now - self.started_at < self.safety_startup_grace_sec:
            return False
        if not self._vehicle_state_fresh(now) or not self._safety_status_fresh(now):
            return True
        if self.vehicle_state is None or self.safety_status is None:
            return True
        if (
            not self.vehicle_state.connected
            or self.vehicle_state.failsafe
            or not self.vehicle_state.local_position_valid
        ):
            return True
        return self.safety_status.severity == SafetyStatus.CRITICAL

    def _vehicle_state_fresh(self, now):
        return (
            self.last_vehicle_state_time is not None
            and now - self.last_vehicle_state_time
            <= self.vehicle_state_timeout_sec
        )

    def _safety_status_fresh(self, now):
        return (
            self.last_safety_status_time is not None
            and now - self.last_safety_status_time
            <= self.safety_status_timeout_sec
        )

    def _safety_directive_fresh(self, now):
        return (
            self.last_safety_directive_time is not None
            and now - self.last_safety_directive_time
            <= self.safety_status_timeout_sec
        )

    def _return_home_available(self):
        return self.home_position is not None and self._vehicle_position() is not None

    def _vehicle_position(self):
        if not self.vehicle_state or not self.vehicle_state.local_position_valid:
            return None
        return (
            float(self.vehicle_state.position.x),
            float(self.vehicle_state.position.y),
            float(self.vehicle_state.position.z),
        )

    def _reached_takeoff_altitude(self):
        position = self._vehicle_position()
        if position is None:
            return False
        return abs(position[2] + abs(self.takeoff_altitude)) <= 0.35

    def _distance_to(self, waypoint):
        position = self._vehicle_position()
        if position is None:
            return math.inf
        return math.sqrt(
            sum((current - target) ** 2
                for current, target in zip(position, waypoint))
        )

    def _vehicle_state_cb(self, msg):
        self.vehicle_state = msg
        self.last_vehicle_state_time = time.monotonic()

    def _safety_status_cb(self, msg):
        self.safety_status = msg
        self.last_safety_status_time = time.monotonic()

    def _safety_directive_cb(self, msg):
        self.safety_directive = msg
        self.last_safety_directive_time = time.monotonic()

    def _rate_limited(self, key, interval):
        now = time.monotonic()
        last = self.last_service_request.get(key, 0.0)
        if now - last < interval:
            return True
        self.last_service_request[key] = now
        return False

    def _mission_accept(self, response, message):
        response.accepted = True
        response.message = message
        response.resulting_state = int(self.state)
        return response

    def _mission_reject(self, response, message):
        response.accepted = False
        response.message = message
        response.resulting_state = int(self.state)
        return response

    @staticmethod
    def _load_config(config_path):
        if not config_path:
            raise RuntimeError("mission_config parameter is required")
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Mission config not found: {path}")
        with path.open("r", encoding="utf-8") as config_file:
            config = yaml.safe_load(config_file)
        if not isinstance(config, dict) or "mission" not in config:
            raise ValueError("Mission config must contain a mission mapping")
        return config

    def _validate_config(self):
        if self.takeoff_altitude <= 0.0:
            raise ValueError("mission.takeoff_altitude must be > 0")
        if self.acceptance_radius <= 0.0:
            raise ValueError("mission.waypoint_acceptance_radius must be > 0")
        if self.state_timeout_sec <= 0.0:
            raise ValueError("mission.state_timeout_sec must be > 0")
        if self.abort_action not in {"land", "return_home"}:
            raise ValueError("mission.abort_action must be land or return_home")
        if not self.waypoints:
            raise ValueError("mission.waypoints must not be empty")
        for index, waypoint in enumerate(self.waypoints):
            if len(waypoint) != 3:
                raise ValueError(f"Waypoint {index} must have three values")
            if waypoint[2] > 0.0:
                raise ValueError(
                    f"Waypoint {index} must use NED z <= 0"
                )


def main(args=None):
    rclpy.init(args=args)
    node = MissionManager()
    rclpy.spin(node)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == "__main__":
    main()
