import math
import time
from dataclasses import dataclass
from typing import Optional

from px4_msgs.msg import (
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleCommand,
    VehicleLandDetected,
    VehicleLocalPosition,
    VehicleStatus,
)
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)


@dataclass
class TelemetrySnapshot:
    connected: bool
    armed: bool
    landed: bool
    nav_state: int
    failsafe: bool
    preflight_checks_pass: bool
    local_position_valid: bool
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float


class PX4Interface:
    """
    PX4 uXRCE-DDS topic interface for offboard position missions.

    This layer owns PX4 topic names and message details. Mission logic only
    requests intent and reads telemetry-derived state.
    """

    OFFBOARD_MODE_PARAM = 6.0
    CUSTOM_MAIN_MODE_PARAM = 1.0

    VEHICLE_COMMAND_TOPIC = "/fmu/in/vehicle_command"
    OFFBOARD_CONTROL_MODE_TOPIC = "/fmu/in/offboard_control_mode"
    TRAJECTORY_SETPOINT_TOPIC = "/fmu/in/trajectory_setpoint"
    VEHICLE_STATUS_TOPIC = "/fmu/out/vehicle_status_v1"
    VEHICLE_LOCAL_POSITION_TOPIC = "/fmu/out/vehicle_local_position_v1"
    VEHICLE_LAND_DETECTED_TOPIC = "/fmu/out/vehicle_land_detected"

    def __init__(self, node):
        self.node = node

        self.vehicle_status: Optional[VehicleStatus] = None
        self.local_position: Optional[VehicleLocalPosition] = None
        self.land_detected: Optional[VehicleLandDetected] = None

        self.last_status_time = 0.0
        self.last_position_time = 0.0
        self.last_land_time = 0.0

        self.current_setpoint: Optional[tuple[float, float, float]] = None
        self.takeoff_origin_xy: Optional[tuple[float, float]] = None
        self.current_yaw = math.nan
        self.offboard_requested = False
        self.last_offboard_command_time = 0.0
        self.last_arm_command_time = 0.0
        self.last_disarm_command_time = 0.0
        self.last_land_command_time = 0.0
        self.last_telemetry_log_time = 0.0
        self.last_preflight_wait_log_time = 0.0

        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )

        self.vehicle_command_pub = node.create_publisher(
            VehicleCommand, self.VEHICLE_COMMAND_TOPIC, qos
        )
        self.offboard_control_mode_pub = node.create_publisher(
            OffboardControlMode, self.OFFBOARD_CONTROL_MODE_TOPIC, qos
        )
        self.trajectory_setpoint_pub = node.create_publisher(
            TrajectorySetpoint, self.TRAJECTORY_SETPOINT_TOPIC, qos
        )

        node.create_subscription(
            VehicleStatus,
            self.VEHICLE_STATUS_TOPIC,
            self._vehicle_status_cb,
            qos,
        )
        node.create_subscription(
            VehicleLocalPosition,
            self.VEHICLE_LOCAL_POSITION_TOPIC,
            self._local_position_cb,
            qos,
        )
        node.create_subscription(
            VehicleLandDetected,
            self.VEHICLE_LAND_DETECTED_TOPIC,
            self._land_detected_cb,
            qos,
        )

    def update(self):
        if self.offboard_requested:
            self._publish_offboard_control_mode()

        if self.current_setpoint is not None:
            self._publish_trajectory_setpoint(*self.current_setpoint, self.current_yaw)

        self._log_basic_telemetry()

    def request_arm(self):
        if not self.preflight_checks_pass():
            self.log_waiting_for_preflight()
            return

        if self._rate_limited("arm"):
            return

        self._publish_vehicle_command(
            VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM,
            param1=float(VehicleCommand.ARMING_ACTION_ARM),
        )
        self.last_arm_command_time = time.time()
        self.node.get_logger().info("Arm command sent")

    def request_disarm(self):
        if self._rate_limited("disarm"):
            return

        self._publish_vehicle_command(
            VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM,
            param1=float(VehicleCommand.ARMING_ACTION_DISARM),
        )
        self.last_disarm_command_time = time.time()
        self.node.get_logger().info("Disarm command sent")

    def request_takeoff(self, target_z_ned: float):
        if not self.has_local_position():
            self.node.get_logger().warn("Waiting for valid local position before takeoff")
            return

        if self.takeoff_origin_xy is None:
            x, y, _ = self.position()
            self.takeoff_origin_xy = (x, y)

        x, y = self.takeoff_origin_xy
        self.request_goto_waypoint(x, y, target_z_ned)

    def request_goto_waypoint(self, x: float, y: float, z: float):
        self.current_setpoint = (float(x), float(y), float(z))
        self.offboard_requested = True
        self._request_offboard_mode()

    def hold_current_position(self):
        if not self.has_local_position():
            self.node.get_logger().warn("Cannot hold position without valid local position")
            return False

        x, y, z = self.position()
        self.request_goto_waypoint(x, y, z)
        return True

    def request_land(self):
        self.current_setpoint = None
        self.offboard_requested = False

        if self._rate_limited("land"):
            return

        self._publish_vehicle_command(VehicleCommand.VEHICLE_CMD_NAV_LAND)
        self.last_land_command_time = time.time()
        self.node.get_logger().warn("Land command sent")

    def is_connected(self) -> bool:
        now = time.time()
        return (
            self.vehicle_status is not None
            and self.local_position is not None
            and self.land_detected is not None
            and (now - self.last_status_time) <= 2.0
            and (now - self.last_position_time) <= 2.0
            and (now - self.last_land_time) <= 2.0
        )

    def has_local_position(self) -> bool:
        if self.local_position is None:
            return False

        return bool(self.local_position.xy_valid and self.local_position.z_valid)

    def is_armed(self) -> bool:
        return (
            self.vehicle_status is not None
            and self.vehicle_status.arming_state
            == VehicleStatus.ARMING_STATE_ARMED
        )

    def is_disarmed(self) -> bool:
        return (
            self.vehicle_status is not None
            and self.vehicle_status.arming_state
            == VehicleStatus.ARMING_STATE_DISARMED
        )

    def is_landed(self) -> bool:
        return self.land_detected is not None and bool(self.land_detected.landed)

    def in_offboard_mode(self) -> bool:
        return (
            self.vehicle_status is not None
            and self.vehicle_status.nav_state
            == VehicleStatus.NAVIGATION_STATE_OFFBOARD
        )

    def in_px4_failsafe(self) -> bool:
        return self.vehicle_status is not None and bool(self.vehicle_status.failsafe)

    def preflight_checks_pass(self) -> bool:
        return (
            self.vehicle_status is not None
            and bool(self.vehicle_status.pre_flight_checks_pass)
        )

    def reached_takeoff_altitude(self) -> bool:
        if self.current_setpoint is None:
            return False
        return abs(self.position()[2] - self.current_setpoint[2]) <= 0.35

    def distance_to(self, waypoint) -> float:
        if not self.has_local_position():
            return math.inf

        x, y, z = waypoint
        px, py, pz = self.position()
        return math.sqrt((px - x) ** 2 + (py - y) ** 2 + (pz - z) ** 2)

    def position(self) -> tuple[float, float, float]:
        if self.local_position is None:
            return (math.nan, math.nan, math.nan)

        return (
            float(self.local_position.x),
            float(self.local_position.y),
            float(self.local_position.z),
        )

    def get_state(self) -> TelemetrySnapshot:
        x, y, z = self.position()

        return TelemetrySnapshot(
            connected=self.is_connected(),
            armed=self.is_armed(),
            landed=self.is_landed(),
            nav_state=self.vehicle_status.nav_state if self.vehicle_status else -1,
            failsafe=self.in_px4_failsafe(),
            preflight_checks_pass=self.preflight_checks_pass(),
            local_position_valid=self.has_local_position(),
            x=x,
            y=y,
            z=z,
            vx=float(self.local_position.vx) if self.local_position else math.nan,
            vy=float(self.local_position.vy) if self.local_position else math.nan,
            vz=float(self.local_position.vz) if self.local_position else math.nan,
        )

    def _request_offboard_mode(self):
        if self.in_offboard_mode():
            return

        now = time.time()
        if now - self.last_offboard_command_time < 1.0:
            return

        self._publish_vehicle_command(
            VehicleCommand.VEHICLE_CMD_DO_SET_MODE,
            param1=self.CUSTOM_MAIN_MODE_PARAM,
            param2=self.OFFBOARD_MODE_PARAM,
        )
        self.last_offboard_command_time = now
        self.node.get_logger().info("Offboard mode command sent")

    def _publish_offboard_control_mode(self):
        msg = OffboardControlMode()
        msg.timestamp = self._timestamp_us()
        msg.position = True
        msg.velocity = False
        msg.acceleration = False
        msg.attitude = False
        msg.body_rate = False
        msg.thrust_and_torque = False
        msg.direct_actuator = False
        self.offboard_control_mode_pub.publish(msg)

    def _publish_trajectory_setpoint(self, x: float, y: float, z: float, yaw: float):
        msg = TrajectorySetpoint()
        msg.timestamp = self._timestamp_us()
        msg.position = [float(x), float(y), float(z)]
        msg.velocity = [math.nan, math.nan, math.nan]
        msg.acceleration = [math.nan, math.nan, math.nan]
        msg.jerk = [math.nan, math.nan, math.nan]
        msg.yaw = float(yaw)
        msg.yawspeed = math.nan
        self.trajectory_setpoint_pub.publish(msg)

    def _publish_vehicle_command(
        self,
        command: int,
        param1: float = 0.0,
        param2: float = 0.0,
        param3: float = 0.0,
        param4: float = 0.0,
        param5: float = 0.0,
        param6: float = 0.0,
        param7: float = 0.0,
    ):
        msg = VehicleCommand()
        msg.timestamp = self._timestamp_us()
        msg.param1 = float(param1)
        msg.param2 = float(param2)
        msg.param3 = float(param3)
        msg.param4 = float(param4)
        msg.param5 = float(param5)
        msg.param6 = float(param6)
        msg.param7 = float(param7)
        msg.command = int(command)
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.confirmation = 0
        msg.from_external = True
        self.vehicle_command_pub.publish(msg)

    def _vehicle_status_cb(self, msg: VehicleStatus):
        self.vehicle_status = msg
        self.last_status_time = time.time()

    def _local_position_cb(self, msg: VehicleLocalPosition):
        self.local_position = msg
        self.last_position_time = time.time()

    def _land_detected_cb(self, msg: VehicleLandDetected):
        self.land_detected = msg
        self.last_land_time = time.time()

    def _timestamp_us(self) -> int:
        return int(self.node.get_clock().now().nanoseconds / 1000)

    def _rate_limited(self, command_name: str, interval_sec: float = 1.0) -> bool:
        now = time.time()
        last_time_by_command = {
            "arm": self.last_arm_command_time,
            "disarm": self.last_disarm_command_time,
            "land": self.last_land_command_time,
        }
        return now - last_time_by_command[command_name] < interval_sec

    def _log_basic_telemetry(self):
        now = time.time()
        if now - self.last_telemetry_log_time < 2.0:
            return

        self.last_telemetry_log_time = now
        state = self.get_state()
        self.node.get_logger().info(
            "Telemetry: "
            f"connected={state.connected}, armed={state.armed}, "
            f"landed={state.landed}, nav_state={state.nav_state}, "
            f"failsafe={state.failsafe}, preflight={state.preflight_checks_pass}, "
            f"position=({state.x:.2f}, {state.y:.2f}, {state.z:.2f})"
        )

    def log_waiting_for_preflight(self):
        now = time.time()
        if now - self.last_preflight_wait_log_time < 2.0:
            return

        self.last_preflight_wait_log_time = now
        self.node.get_logger().warn(
            "Waiting for PX4 preflight health checks before arming"
        )
