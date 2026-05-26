import math
from dataclasses import dataclass


@dataclass
class VehicleState:
    armed: bool = False
    connected: bool = False
    mode: str = "UNKNOWN"
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0


class PX4Interface:
    """
    Thin abstraction layer between mission logic and PX4/MAVROS.

    Later, this class can wrap MAVROS services/topics.
    For now, keep the mission manager independent from low-level details.
    """

    def __init__(self, node):
        self.node = node
        self.state = VehicleState(connected=True)

    def arm(self) -> bool:
        self.node.get_logger().info("Arming vehicle")
        self.state.armed = True
        return True

    def disarm(self) -> bool:
        self.node.get_logger().info("Disarming vehicle")
        self.state.armed = False
        return True

    def takeoff(self, altitude: float) -> bool:
        if not self.state.armed:
            self.node.get_logger().error("Cannot takeoff: vehicle not armed")
            return False

        self.node.get_logger().info(f"Taking off to {altitude:.1f} m")
        self.state.z = altitude
        return True

    def goto_waypoint(self, x: float, y: float, z: float) -> bool:
        if not self.state.armed:
            self.node.get_logger().error("Cannot go to waypoint: vehicle not armed")
            return False

        self.node.get_logger().info(
            f"Commanding waypoint: x={x:.1f}, y={y:.1f}, z={z:.1f}"
        )

        # For initial simulation skeleton, fake perfect movement.
        # Later, replace this with MAVROS setpoint publishing + real odometry feedback.
        self.state.x = x
        self.state.y = y
        self.state.z = z
        return True

    def land(self) -> bool:
        self.node.get_logger().info("Landing vehicle")
        self.state.z = 0.0
        return True

    def get_state(self) -> VehicleState:
        return self.state

    def distance_to(self, waypoint) -> float:
        x, y, z = waypoint
        return math.sqrt(
            (self.state.x - x) ** 2
            + (self.state.y - y) ** 2
            + (self.state.z - z) ** 2
        )
