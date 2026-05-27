import math
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional


@dataclass
class VehicleState:
    armed: bool = False
    connected: bool = False
    mode: str = "UNKNOWN"
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0


class CommandType(Enum):
    ARM = auto()
    TAKEOFF = auto()
    GOTO = auto()
    LAND = auto()
    DISARM = auto()


class PX4Interface:
    """
    Thin abstraction layer between mission logic and PX4 ROS topics.

    The mission layer sends intent (request_*) and reads status (is_*/reached_*).
    This matches asynchronous PX4 command + telemetry behavior.
    """

    def __init__(self, node):
        self.node = node
        self.state = VehicleState(connected=True)
        self.pending_command: Optional[CommandType] = None
        self.command_start_time = 0.0

        self.takeoff_target_z: Optional[float] = None
        self.goto_target: Optional[tuple[float, float, float]] = None

        self.command_delay_sec = 0.5
        self.horizontal_speed_mps = 3.0
        self.vertical_speed_mps = 2.0

    def _start_command(self, command: CommandType, log: str):
        if self.pending_command == command:
            return
        if self.pending_command is not None:
            self.node.get_logger().warn(
                f"Command {command.name} ignored; {self.pending_command.name} in progress"
            )
            return

        self.pending_command = command
        self.command_start_time = self.node.get_clock().now().nanoseconds / 1e9
        self.node.get_logger().info(log)

    def _command_delay_elapsed(self) -> bool:
        now = self.node.get_clock().now().nanoseconds / 1e9
        return (now - self.command_start_time) >= self.command_delay_sec

    def request_arm(self):
        self._start_command(CommandType.ARM, "Arming vehicle")

    def is_armed(self) -> bool:
        return self.state.armed

    def request_disarm(self):
        self._start_command(CommandType.DISARM, "Disarming vehicle")

    def is_disarmed(self) -> bool:
        return not self.state.armed

    def request_takeoff(self, target_z_ned: float):
        if not self.state.armed:
            self.node.get_logger().error("Cannot takeoff: vehicle not armed")
            return

        self.takeoff_target_z = target_z_ned
        self._start_command(
            CommandType.TAKEOFF, f"Taking off to z={target_z_ned:.1f} m (NED)"
        )

    def reached_takeoff_altitude(self) -> bool:
        if self.takeoff_target_z is None:
            return False
        return abs(self.state.z - self.takeoff_target_z) <= 0.2

    def request_goto_waypoint(self, x: float, y: float, z: float):
        if not self.state.armed:
            self.node.get_logger().error("Cannot go to waypoint: vehicle not armed")
            return

        self.goto_target = (x, y, z)
        self._start_command(
            CommandType.GOTO,
            f"Commanding waypoint: x={x:.1f}, y={y:.1f}, z={z:.1f} (NED)",
        )

    def reached_waypoint(self, waypoint) -> bool:
        return self.distance_to(waypoint) <= 0.2

    def request_land(self):
        self._start_command(CommandType.LAND, "Landing vehicle")

    def is_landed(self) -> bool:
        return abs(self.state.z) <= 0.1

    def update(self):
        if self.pending_command is None:
            return

        if self.pending_command == CommandType.ARM:
            if self._command_delay_elapsed():
                self.state.armed = True
                self.pending_command = None
            return

        if self.pending_command == CommandType.DISARM:
            if self._command_delay_elapsed():
                self.state.armed = False
                self.pending_command = None
            return

        if self.pending_command == CommandType.TAKEOFF:
            if self.takeoff_target_z is None:
                self.pending_command = None
                return

            self._move_towards(
                self.state.x,
                self.state.y,
                self.takeoff_target_z,
                self.vertical_speed_mps,
            )
            if self.reached_takeoff_altitude():
                self.pending_command = None
            return

        if self.pending_command == CommandType.GOTO:
            if self.goto_target is None:
                self.pending_command = None
                return

            tx, ty, tz = self.goto_target
            self._move_towards(tx, ty, tz, self.horizontal_speed_mps)
            if self.reached_waypoint(self.goto_target):
                self.pending_command = None
            return

        if self.pending_command == CommandType.LAND:
            self._move_towards(self.state.x, self.state.y,
                               0.0, self.vertical_speed_mps)
            if self.is_landed():
                self.pending_command = None
            return

    def _move_towards(self, tx: float, ty: float, tz: float, speed: float):
        dx = tx - self.state.x
        dy = ty - self.state.y
        dz = tz - self.state.z
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)

        if dist <= 1e-6:
            self.state.x, self.state.y, self.state.z = tx, ty, tz
            return

        step = min(speed, dist)
        scale = step / dist
        self.state.x += dx * scale
        self.state.y += dy * scale
        self.state.z += dz * scale

    def get_state(self) -> VehicleState:
        return self.state

    def distance_to(self, waypoint) -> float:
        x, y, z = waypoint
        return math.sqrt(
            (self.state.x - x) ** 2
            + (self.state.y - y) ** 2
            + (self.state.z - z) ** 2
        )
