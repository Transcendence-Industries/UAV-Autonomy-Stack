import math
import time
from enum import Enum, auto
from pathlib import Path

import rclpy
import yaml
from rclpy.node import Node

from mission_manager.px4_interface import PX4Interface


class MissionState(Enum):
    IDLE = auto()
    ARMING = auto()
    TAKEOFF = auto()
    WAYPOINT_MISSION = auto()
    LANDING = auto()
    DISARMING = auto()
    COMPLETE = auto()
    FAILSAFE = auto()


class MissionManager(Node):
    def __init__(self):
        super().__init__("mission_manager")

        self.declare_parameter("mission_config", "")
        self.declare_parameter("shutdown_on_complete", True)

        config_path = self.get_parameter("mission_config").value
        self.config = self.load_config(config_path)

        self.px4 = PX4Interface(self)

        self.state = MissionState.IDLE
        self.state_start_time = time.time()
        self.current_waypoint_index = 0
        self.failsafe_executed = False
        self.complete_handled = False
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

        self.timer = self.create_timer(1.0, self.control_loop)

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
        self.get_logger().info(
            f"Transition: {self.state.name} -> {new_state.name}")
        self.state = new_state
        self.state_start_time = time.time()

    def state_timed_out(self) -> bool:
        return time.time() - self.state_start_time > self.state_timeout_sec

    def control_loop(self):
        self.px4.update()

        if self.state_timed_out() and self.state not in [
            MissionState.COMPLETE,
            MissionState.FAILSAFE,
        ]:
            self.get_logger().error(f"State timeout in {self.state.name}")
            self.transition_to(MissionState.FAILSAFE)

        if self.state == MissionState.IDLE:
            self.transition_to(MissionState.ARMING)

        elif self.state == MissionState.ARMING:
            self.px4.request_arm()
            if self.px4.is_armed():
                self.transition_to(MissionState.TAKEOFF)

        elif self.state == MissionState.TAKEOFF:
            self.px4.request_takeoff(self.takeoff_target_z_ned)
            if self.px4.reached_takeoff_altitude():
                self.transition_to(MissionState.WAYPOINT_MISSION)

        elif self.state == MissionState.WAYPOINT_MISSION:
            self.execute_waypoint_mission()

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

        if distance <= self.acceptance_radius and self.px4.reached_waypoint(waypoint):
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
            self.destroy_node()
            rclpy.shutdown()

    def handle_failsafe(self):
        if self.failsafe_executed:
            return

        self.get_logger().warn("Failsafe active: attempting emergency landing")
        self.px4.request_land()
        self.px4.request_disarm()
        self.failsafe_executed = True
        self.get_logger().warn("Failsafe command sequence issued")


def main(args=None):
    rclpy.init(args=args)
    node = MissionManager()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
