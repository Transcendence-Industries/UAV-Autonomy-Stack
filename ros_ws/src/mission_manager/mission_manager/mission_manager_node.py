import time
import yaml
from enum import Enum, auto
from pathlib import Path

import rclpy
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

        config_path = self.get_parameter("mission_config").value
        self.config = self.load_config(config_path)

        self.px4 = PX4Interface(self)

        self.state = MissionState.IDLE
        self.state_start_time = time.time()
        self.current_waypoint_index = 0

        mission_cfg = self.config["mission"]
        self.takeoff_altitude = mission_cfg["takeoff_altitude"]
        self.waypoints = mission_cfg["waypoints"]
        self.acceptance_radius = mission_cfg["waypoint_acceptance_radius"]
        self.state_timeout_sec = mission_cfg["state_timeout_sec"]
        self.land_after_mission = mission_cfg["land_after_mission"]

        self.timer = self.create_timer(1.0, self.control_loop)

        self.get_logger().info("Mission manager initialized")

    def load_config(self, config_path: str) -> dict:
        if not config_path:
            raise RuntimeError("mission_config parameter is required")

        path = Path(config_path)

        if not path.exists():
            raise FileNotFoundError(f"Mission config not found: {path}")

        with open(path, "r") as f:
            return yaml.safe_load(f)

    def transition_to(self, new_state: MissionState):
        self.get_logger().info(
            f"Transition: {self.state.name} → {new_state.name}")
        self.state = new_state
        self.state_start_time = time.time()

    def state_timed_out(self) -> bool:
        return time.time() - self.state_start_time > self.state_timeout_sec

    def control_loop(self):
        if self.state_timed_out() and self.state not in [
            MissionState.COMPLETE,
            MissionState.FAILSAFE,
        ]:
            self.get_logger().error(f"State timeout in {self.state.name}")
            self.transition_to(MissionState.FAILSAFE)

        if self.state == MissionState.IDLE:
            self.transition_to(MissionState.ARMING)

        elif self.state == MissionState.ARMING:
            success = self.px4.arm()
            if success:
                self.transition_to(MissionState.TAKEOFF)
            else:
                self.transition_to(MissionState.FAILSAFE)

        elif self.state == MissionState.TAKEOFF:
            success = self.px4.takeoff(self.takeoff_altitude)
            if success:
                self.transition_to(MissionState.WAYPOINT_MISSION)
            else:
                self.transition_to(MissionState.FAILSAFE)

        elif self.state == MissionState.WAYPOINT_MISSION:
            self.execute_waypoint_mission()

        elif self.state == MissionState.LANDING:
            success = self.px4.land()
            if success:
                self.transition_to(MissionState.DISARMING)
            else:
                self.transition_to(MissionState.FAILSAFE)

        elif self.state == MissionState.DISARMING:
            success = self.px4.disarm()
            if success:
                self.transition_to(MissionState.COMPLETE)
            else:
                self.transition_to(MissionState.FAILSAFE)

        elif self.state == MissionState.COMPLETE:
            self.get_logger().info("Mission complete")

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

        success = self.px4.goto_waypoint(*waypoint)

        if not success:
            self.transition_to(MissionState.FAILSAFE)
            return

        distance = self.px4.distance_to(waypoint)

        if distance <= self.acceptance_radius:
            self.get_logger().info(
                f"Reached waypoint {self.current_waypoint_index}: {waypoint}"
            )
            self.current_waypoint_index += 1

    def handle_failsafe(self):
        self.get_logger().warn("Failsafe active: attempting emergency landing")
        self.px4.land()
        self.px4.disarm()
        self.get_logger().warn("Failsafe landing complete")


def main(args=None):
    rclpy.init(args=args)
    node = MissionManager()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
