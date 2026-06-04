import json
import math
import time
from enum import Enum, auto
from pathlib import Path

import rclpy
import yaml
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger

from mission_manager.px4_interface import PX4Interface


class MissionState(Enum):
    IDLE = auto()
    WAITING_FOR_PX4 = auto()
    READY = auto()
    ARMING = auto()
    TAKEOFF = auto()
    WAYPOINT_MISSION = auto()
    PAUSED = auto()
    LANDING = auto()
    DISARMING = auto()
    COMPLETE = auto()
    FAILSAFE = auto()


class MissionManager(Node):
    def __init__(self):
        super().__init__("mission_manager")

        self.declare_parameter("mission_config", "")
        self.declare_parameter("shutdown_on_complete", False)

        config_path = self.get_parameter("mission_config").value
        self.config = self.load_config(config_path)

        self.px4 = PX4Interface(self)

        self.state = MissionState.IDLE
        self.state_start_time = time.time()
        self.paused_from_state = None
        self.current_waypoint_index = 0
        self.failsafe_executed = False
        self.complete_handled = False
        self.mission_started = False
        self.last_telemetry_publish_time = 0.0
        self.shutdown_on_complete = bool(
            self.get_parameter("shutdown_on_complete").value
        )

        mission_cfg = self.config["mission"]
        self.takeoff_altitude = float(mission_cfg["takeoff_altitude"])
        self.takeoff_target_z_ned = -abs(self.takeoff_altitude)
        self.waypoints = [tuple(wp) for wp in mission_cfg["waypoints"]]
        self.acceptance_radius = float(
            mission_cfg["waypoint_acceptance_radius"])
        self.state_timeout_sec = float(mission_cfg["state_timeout_sec"])
        self.land_after_mission = bool(mission_cfg["land_after_mission"])

        self._validate_mission_config()

        self.telemetry_pub = self.create_publisher(
            String, "mission_manager/telemetry", 10
        )
        self.abort_service = self.create_service(
            Trigger, "mission_manager/abort", self.handle_abort_request
        )
        self.start_service = self.create_service(
            Trigger, "mission_manager/start", self.handle_start_request
        )
        self.pause_service = self.create_service(
            Trigger, "mission_manager/pause", self.handle_pause_request
        )
        self.resume_service = self.create_service(
            Trigger, "mission_manager/resume", self.handle_resume_request
        )
        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info("Mission manager initialized")

    def load_config(self, config_path: str) -> dict:
        if not config_path:
            raise RuntimeError("mission_config parameter is required")

        path = Path(config_path)

        if not path.exists():
            raise FileNotFoundError(f"Mission config not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Mission config root must be a mapping")

        if "mission" not in config:
            raise ValueError("Mission config must contain 'mission' section")

        return config

    def _validate_mission_config(self):
        mission_cfg = self.config["mission"]
        required = [
            "takeoff_altitude",
            "waypoints",
            "waypoint_acceptance_radius",
            "state_timeout_sec",
            "land_after_mission",
        ]

        missing = [k for k in required if k not in mission_cfg]
        if missing:
            raise ValueError(f"Missing mission config keys: {missing}")

        if self.takeoff_altitude <= 0.0:
            raise ValueError("mission.takeoff_altitude must be > 0")
        if self.acceptance_radius <= 0.0:
            raise ValueError("mission.waypoint_acceptance_radius must be > 0")
        if self.state_timeout_sec <= 0.0:
            raise ValueError("mission.state_timeout_sec must be > 0")

        if not isinstance(mission_cfg["waypoints"], list) or not mission_cfg["waypoints"]:
            raise ValueError("mission.waypoints must be a non-empty list")

        for i, wp in enumerate(self.waypoints):
            if len(wp) != 3:
                raise ValueError(f"Waypoint {i} must be [x, y, z]")

            x, y, z = wp
            for v in (x, y, z):
                if not isinstance(v, (int, float)):
                    raise ValueError(
                        f"Waypoint {i} contains non-numeric values")

            if z > 0.0:
                raise ValueError(
                    f"Waypoint {i} has z={z}; expected NED convention (z <= 0)"
                )

        # Guard against immediate completion due to inconsistent altitude signs.
        if math.isclose(self.takeoff_target_z_ned, 0.0, abs_tol=1e-6):
            raise ValueError("Takeoff target z cannot be zero")

    def transition_to(self, new_state: MissionState):
        if self.state == new_state:
            return

        self.get_logger().info(
            f"Transition: {self.state.name} -> {new_state.name}")
        self.state = new_state
        self.state_start_time = time.time()

    def state_timed_out(self) -> bool:
        return time.time() - self.state_start_time > self.state_timeout_sec

    def control_loop(self):
        self.px4.update()
        self.publish_basic_telemetry()

        if self.should_enter_failsafe():
            self.transition_to(MissionState.FAILSAFE)

        if self.state_timed_out() and self.state not in [
            MissionState.IDLE,
            MissionState.WAITING_FOR_PX4,
            MissionState.READY,
            MissionState.PAUSED,
            MissionState.COMPLETE,
            MissionState.FAILSAFE,
        ]:
            self.get_logger().error(f"State timeout in {self.state.name}")
            self.transition_to(MissionState.FAILSAFE)

        if self.state == MissionState.IDLE:
            self.transition_to(MissionState.WAITING_FOR_PX4)

        elif self.state == MissionState.WAITING_FOR_PX4:
            if self.px4.is_connected() and self.px4.has_local_position():
                self.get_logger().info("PX4 telemetry ready")
                self.transition_to(MissionState.READY)

        elif self.state == MissionState.READY:
            pass

        elif self.state == MissionState.ARMING:
            self.px4.request_takeoff(self.takeoff_target_z_ned)

            if not self.px4.preflight_checks_pass():
                self.px4.log_waiting_for_preflight()
                return

            self.px4.request_arm()
            if self.px4.is_armed():
                self.transition_to(MissionState.TAKEOFF)

        elif self.state == MissionState.TAKEOFF:
            self.px4.request_takeoff(self.takeoff_target_z_ned)
            if self.px4.reached_takeoff_altitude():
                self.transition_to(MissionState.WAYPOINT_MISSION)

        elif self.state == MissionState.WAYPOINT_MISSION:
            self.execute_waypoint_mission()

        elif self.state == MissionState.PAUSED:
            pass

        elif self.state == MissionState.LANDING:
            self.px4.request_land()
            if self.px4.is_landed():
                self.transition_to(MissionState.DISARMING)

        elif self.state == MissionState.DISARMING:
            self.px4.request_disarm()
            if self.px4.is_disarmed():
                self.transition_to(MissionState.COMPLETE)

        elif self.state == MissionState.COMPLETE:
            self.handle_complete()

        elif self.state == MissionState.FAILSAFE:
            self.handle_failsafe()

    def execute_waypoint_mission(self):
        if self.current_waypoint_index >= len(self.waypoints):
            self.get_logger().info("All waypoints reached")

            if self.land_after_mission:
                self.transition_to(MissionState.LANDING)
            else:
                self.transition_to(MissionState.COMPLETE)

            return

        waypoint = self.waypoints[self.current_waypoint_index]
        self.px4.request_goto_waypoint(*waypoint)

        distance = self.px4.distance_to(waypoint)

        if distance <= self.acceptance_radius:
            self.get_logger().info(
                f"Reached waypoint {self.current_waypoint_index}: {waypoint}"
            )
            self.current_waypoint_index += 1

    def handle_complete(self):
        if self.complete_handled:
            return

        self.complete_handled = True
        self.get_logger().info("Mission complete")

        if self.shutdown_on_complete:
            self.get_logger().info("Shutting down mission_manager")
            rclpy.shutdown()

    def handle_failsafe(self):
        if self.px4.is_landed():
            self.px4.request_disarm()
            self.failsafe_executed = True
            return

        if not self.failsafe_executed:
            self.get_logger().warn("Failsafe active: commanding emergency landing")
            self.failsafe_executed = True

        self.px4.request_land()

    def should_enter_failsafe(self) -> bool:
        if self.state in [
            MissionState.IDLE,
            MissionState.WAITING_FOR_PX4,
            MissionState.READY,
            MissionState.COMPLETE,
            MissionState.FAILSAFE,
        ]:
            return False

        if self.px4.in_px4_failsafe():
            self.get_logger().error("PX4 reported failsafe")
            return True

        if self.mission_started and not self.px4.is_connected():
            self.get_logger().error("PX4 telemetry lost during mission")
            return True

        return False

    def publish_basic_telemetry(self):
        now = time.time()
        if now - self.last_telemetry_publish_time < 1.0:
            return

        self.last_telemetry_publish_time = now
        state = self.px4.get_state()
        msg = String()
        msg.data = json.dumps(
            {
                "mission_state": self.state.name,
                "current_waypoint_index": self.current_waypoint_index,
                "startable": self.can_start(),
                "pausable": self.can_pause(),
                "resumable": self.can_resume(),
                "abortable": self.can_abort(),
                "connected": state.connected,
                "armed": state.armed,
                "landed": state.landed,
                "nav_state": state.nav_state,
                "failsafe": state.failsafe,
                "preflight_checks_pass": state.preflight_checks_pass,
                "local_position_valid": state.local_position_valid,
                "position_ned": {
                    "x": self.json_number(state.x),
                    "y": self.json_number(state.y),
                    "z": self.json_number(state.z),
                },
                "velocity_ned": {
                    "x": self.json_number(state.vx),
                    "y": self.json_number(state.vy),
                    "z": self.json_number(state.vz),
                },
            }
        )
        self.telemetry_pub.publish(msg)

    def handle_start_request(self, request, response):
        del request

        if not self.can_start():
            response.success = False
            response.message = f"Mission cannot start from {self.state.name}"
            return response

        self.get_logger().info("Mission start requested")
        self.current_waypoint_index = 0
        self.failsafe_executed = False
        self.complete_handled = False
        self.mission_started = True
        self.paused_from_state = None
        self.px4.takeoff_origin_xy = None
        self.transition_to(MissionState.ARMING)
        response.success = True
        response.message = "Mission start accepted"
        return response

    def handle_pause_request(self, request, response):
        del request

        if not self.can_pause():
            response.success = False
            response.message = f"Mission cannot pause from {self.state.name}"
            return response

        if not self.px4.hold_current_position():
            response.success = False
            response.message = "Cannot pause without valid local position"
            return response

        self.get_logger().warn("Mission pause requested")
        self.paused_from_state = self.state
        self.transition_to(MissionState.PAUSED)
        response.success = True
        response.message = "Mission paused"
        return response

    def handle_resume_request(self, request, response):
        del request

        if not self.can_resume():
            response.success = False
            response.message = f"Mission cannot resume from {self.state.name}"
            return response

        resume_state = self.paused_from_state or MissionState.WAYPOINT_MISSION
        self.get_logger().info("Mission resume requested")
        self.paused_from_state = None
        self.transition_to(resume_state)
        response.success = True
        response.message = "Mission resumed"
        return response

    def handle_abort_request(self, request, response):
        del request

        if not self.can_abort():
            response.success = False
            response.message = f"Mission is already {self.state.name}"
            return response

        self.get_logger().warn("Mission abort requested")
        self.transition_to(MissionState.FAILSAFE)
        response.success = True
        response.message = "Mission abort accepted"
        return response

    def can_start(self) -> bool:
        return self.state in [MissionState.READY, MissionState.COMPLETE]

    def can_pause(self) -> bool:
        return self.state == MissionState.WAYPOINT_MISSION

    def can_resume(self) -> bool:
        return self.state == MissionState.PAUSED

    def can_abort(self) -> bool:
        return self.state not in [
            MissionState.IDLE,
            MissionState.WAITING_FOR_PX4,
            MissionState.READY,
            MissionState.COMPLETE,
            MissionState.FAILSAFE,
        ]

    def json_number(self, value):
        if isinstance(value, float) and not math.isfinite(value):
            return None

        return value


def main(args=None):
    rclpy.init(args=args)
    node = MissionManager()
    rclpy.spin(node)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == "__main__":
    main()
