import math
import time
from typing import Optional

import rclpy
from autonomy_interfaces.msg import (
    PositionSetpoint,
    SafetyDirective,
    VehicleState,
)
from autonomy_interfaces.srv import SetControlMode, VehicleCommand as VehicleCommandSrv
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from px4_msgs.msg import (
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleCommand,
    VehicleLandDetected,
    VehicleLocalPosition,
    VehicleOdometry,
    VehicleStatus,
)
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)
from rclpy.time import Time
from std_msgs.msg import Bool, Float32
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from flight_controller_bridge.bridge_policy import (
    StaleSetpointAction,
    choose_setpoint_action,
    telemetry_connected,
)
from flight_controller_bridge.localization import (
    baseline_odometry,
    covariance,
    frame_id,
)


class FlightControllerBridge(Node):
    OFFBOARD_MODE_PARAM = 6.0
    CUSTOM_MAIN_MODE_PARAM = 1.0

    def __init__(self):
        super().__init__("flight_controller_bridge")

        self.declare_parameter("vehicle_state_timeout_sec", 0.5)
        self.declare_parameter("vehicle_status_timeout_sec", 0.75)
        self.declare_parameter("land_detected_timeout_sec", 2.0)
        self.declare_parameter("setpoint_timeout_sec", 0.5)
        self.declare_parameter("stale_setpoint_hold_sec", 2.0)
        self.declare_parameter("setpoint_rate_hz", 10.0)
        self.declare_parameter(
            "vehicle_command_topic", "/fmu/in/vehicle_command"
        )
        self.declare_parameter(
            "offboard_control_mode_topic",
            "/fmu/in/offboard_control_mode",
        )
        self.declare_parameter(
            "trajectory_setpoint_topic", "/fmu/in/trajectory_setpoint"
        )
        self.declare_parameter(
            "vehicle_status_topic", "/fmu/out/vehicle_status_v1"
        )
        self.declare_parameter(
            "vehicle_local_position_topic",
            "/fmu/out/vehicle_local_position_v1",
        )
        self.declare_parameter(
            "vehicle_land_detected_topic",
            "/fmu/out/vehicle_land_detected",
        )
        self.declare_parameter("localization", False)
        self.declare_parameter("vehicle_odometry_topic", "/fmu/out/vehicle_odometry")

        self.vehicle_state_timeout_sec = float(
            self.get_parameter("vehicle_state_timeout_sec").value
        )
        self.vehicle_status_timeout_sec = float(
            self.get_parameter("vehicle_status_timeout_sec").value
        )
        self.land_detected_timeout_sec = float(
            self.get_parameter("land_detected_timeout_sec").value
        )
        self.setpoint_timeout_sec = float(
            self.get_parameter("setpoint_timeout_sec").value
        )
        self.stale_setpoint_hold_sec = float(
            self.get_parameter("stale_setpoint_hold_sec").value
        )
        setpoint_rate_hz = float(self.get_parameter("setpoint_rate_hz").value)

        self.vehicle_status: Optional[VehicleStatus] = None
        self.local_position: Optional[VehicleLocalPosition] = None
        self.land_detected: Optional[VehicleLandDetected] = None
        self.last_status_time: Optional[float] = None
        self.last_position_time: Optional[float] = None
        self.last_land_time: Optional[float] = None

        self.setpoint: Optional[PositionSetpoint] = None
        self.last_setpoint_time: Optional[float] = None
        self.hold_setpoint: Optional[tuple[float, float, float]] = None
        self.stale_since: Optional[float] = None
        self.offboard_requested = False
        self.landing_latched = False
        self.last_command_times = {}
        self.battery_connected = True
        self.battery_percentage = 1.0
        self.battery_warning = 0

        px4_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        state_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )

        self.vehicle_command_pub = self.create_publisher(
            VehicleCommand,
            self.get_parameter("vehicle_command_topic").value,
            px4_qos,
        )
        self.offboard_control_mode_pub = self.create_publisher(
            OffboardControlMode,
            self.get_parameter("offboard_control_mode_topic").value,
            px4_qos,
        )
        self.trajectory_setpoint_pub = self.create_publisher(
            TrajectorySetpoint,
            self.get_parameter("trajectory_setpoint_topic").value,
            px4_qos,
        )
        self.vehicle_state_pub = self.create_publisher(
            VehicleState, "vehicle/state", state_qos
        )

        self.create_subscription(
            VehicleStatus,
            self.get_parameter("vehicle_status_topic").value,
            self._vehicle_status_cb,
            px4_qos,
        )
        self.create_subscription(
            VehicleLocalPosition,
            self.get_parameter("vehicle_local_position_topic").value,
            self._local_position_cb,
            px4_qos,
        )
        self.create_subscription(
            VehicleLandDetected,
            self.get_parameter("vehicle_land_detected_topic").value,
            self._land_detected_cb,
            px4_qos,
        )
        if self.get_parameter("localization").value:
            self._setup_baseline_localization(px4_qos)
        self.create_subscription(
            PositionSetpoint,
            "vehicle/position_setpoint",
            self._setpoint_cb,
            1,
        )
        self.create_subscription(
            SafetyDirective,
            "safety/directive",
            self._safety_directive_cb,
            state_qos,
        )
        self.create_subscription(
            Float32,
            "simulation/battery_percentage",
            self._battery_percentage_cb,
            1,
        )
        self.create_subscription(
            Bool,
            "simulation/battery_connected",
            self._battery_connected_cb,
            1,
        )

        self.create_service(
            VehicleCommandSrv, "vehicle/arm", self._handle_arm
        )
        self.create_service(
            VehicleCommandSrv, "vehicle/disarm", self._handle_disarm
        )
        self.create_service(
            VehicleCommandSrv, "vehicle/land", self._handle_land
        )
        self.create_service(
            SetControlMode,
            "vehicle/set_control_mode",
            self._handle_set_control_mode,
        )

        period = 1.0 / max(setpoint_rate_hz, 2.0)
        self.create_timer(period, self._control_loop)
        self.get_logger().info("Flight controller bridge initialized")

    def _setup_baseline_localization(self, px4_qos):
        namespace = self.get_namespace()
        self.odom_frame = frame_id(namespace, "odom")
        self.base_frame = frame_id(namespace, "base_link")
        self.odometry_pub = self.create_publisher(Odometry, "localization/odom", 10)
        self.odom_tf = TransformBroadcaster(self)
        self.sensor_tf = StaticTransformBroadcaster(self)
        self.last_odom_sample_us = 0

        # The Gazebo X500 IMU shares the pose of the model's base_link.
        imu = TransformStamped()
        imu.header.stamp = self.get_clock().now().to_msg()
        imu.header.frame_id = self.base_frame
        imu.child_frame_id = frame_id(namespace, "imu_link")
        imu.transform.rotation.w = 1.0
        self.sensor_tf.sendTransform(imu)
        self.create_subscription(
            VehicleOdometry,
            self.get_parameter("vehicle_odometry_topic").value,
            self._odometry_cb,
            px4_qos,
        )

    def _odometry_cb(self, msg):
        sample_us = int(msg.timestamp_sample)
        # PX4's DDS serializer translates both timestamps to the agent clock.
        stamp_ns = sample_us * 1000
        now = self.get_clock().now()
        sample_age = (now.nanoseconds - stamp_ns) / 1e9
        if (
            sample_us <= self.last_odom_sample_us
            or not 0 <= sample_age <= self.vehicle_state_timeout_sec
            or self._current_position() is None
            or self._age(time.monotonic(), self.last_position_time)
            > self.vehicle_state_timeout_sec
            or msg.pose_frame != VehicleOdometry.POSE_FRAME_NED
            or msg.velocity_frame != VehicleOdometry.VELOCITY_FRAME_NED
        ):
            return

        estimate = baseline_odometry(
            msg.position, msg.q, msg.velocity, msg.angular_velocity
        )
        if estimate is None:
            return

        position, attitude, linear, angular, body_to_odom = estimate
        north_var, east_var, down_var = msg.position_variance
        vx_var, vy_var, vz_var = msg.velocity_variance
        linear_variance = (vy_var, vx_var, vz_var)
        # PX4 publishes angular rates without a variance estimate.
        unknown_variance = (1e6, 1e6, 1e6)
        if not all(math.isfinite(value) for value in linear):
            linear = (0.0, 0.0, 0.0)
            linear_variance = unknown_variance
        if not all(math.isfinite(value) for value in angular):
            angular = (0.0, 0.0, 0.0)

        odom = Odometry()
        odom.header.stamp = Time(
            nanoseconds=stamp_ns, clock_type=now.clock_type
        ).to_msg()
        odom.header.frame_id = self.odom_frame
        odom.child_frame_id = self.base_frame
        pose = odom.pose.pose
        pose.position.x, pose.position.y, pose.position.z = map(float, position)
        quaternion = pose.orientation
        quaternion.x, quaternion.y, quaternion.z, quaternion.w = attitude
        odom.pose.covariance = covariance(
            (east_var, north_var, down_var), msg.orientation_variance,
            angular_rotation=body_to_odom,
        )
        twist = odom.twist.twist
        twist.linear.x, twist.linear.y, twist.linear.z = map(float, linear)
        twist.angular.x, twist.angular.y, twist.angular.z = map(float, angular)
        odom.twist.covariance = covariance(
            linear_variance, unknown_variance, linear_rotation=body_to_odom.T
        )

        transform = TransformStamped()
        transform.header = odom.header
        transform.child_frame_id = odom.child_frame_id
        transform.transform.translation.x = pose.position.x
        transform.transform.translation.y = pose.position.y
        transform.transform.translation.z = pose.position.z
        transform.transform.rotation = pose.orientation
        self.odometry_pub.publish(odom)
        self.odom_tf.sendTransform(transform)
        self.last_odom_sample_us = sample_us

    def _control_loop(self):
        now = time.monotonic()
        self._publish_vehicle_state(now)

        if self.landing_latched:
            self._request_land()
            return

        if not self.offboard_requested:
            return

        action = choose_setpoint_action(
            now=now,
            last_setpoint_time=self.last_setpoint_time,
            stale_since=self.stale_since,
            hold_available=self.hold_setpoint is not None
            or self._current_position() is not None,
            setpoint_timeout_sec=self.setpoint_timeout_sec,
            hold_duration_sec=self.stale_setpoint_hold_sec,
        )
        if action == StaleSetpointAction.STREAM:
            self.stale_since = None
            self.hold_setpoint = None
            self._stream_setpoint(self.setpoint)
            return

        if self.stale_since is None:
            self.stale_since = now
            self.hold_setpoint = self._current_position()
            self.get_logger().error("Position setpoint stale")

        if action == StaleSetpointAction.LAND:
            reason = (
                "stale setpoint hold expired"
                if self.hold_setpoint is not None
                else "stale setpoint without valid local position"
            )
            self._latch_landing(reason)
            return

        self._stream_position(*self.hold_setpoint, yaw=math.nan)

    def _setpoint_cb(self, msg: PositionSetpoint):
        if msg.header.frame_id != "local_ned":
            self.get_logger().error(
                f"Unsupported setpoint frame: {msg.header.frame_id!r}"
            )
            return
        if self.landing_latched:
            self.get_logger().warn("Ignoring setpoint while landing is latched")
            return
        self.setpoint = msg
        self.last_setpoint_time = time.monotonic()

    def _safety_directive_cb(self, msg: SafetyDirective):
        if (
            msg.action == SafetyDirective.LAND
            and msg.severity == SafetyDirective.CRITICAL
        ):
            self._latch_landing(f"safety directive: {msg.reason}")

    def _handle_arm(self, request, response):
        del request
        if not self._connected() or not self._preflight_checks_pass():
            return self._reject(response, "Vehicle is not ready to arm")
        if self.landing_latched:
            return self._reject(response, "Landing is latched")
        self._publish_vehicle_command(
            VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM,
            param1=float(VehicleCommand.ARMING_ACTION_ARM),
        )
        response.accepted = True
        response.message = "Arm command sent"
        return response

    def _handle_disarm(self, request, response):
        del request
        if not self._is_landed():
            return self._reject(response, "In-air disarm is not permitted")
        self._publish_vehicle_command(
            VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM,
            param1=float(VehicleCommand.ARMING_ACTION_DISARM),
        )
        response.accepted = True
        response.message = "Disarm command sent"
        return response

    def _handle_land(self, request, response):
        self._latch_landing(request.reason or "vehicle land service")
        response.accepted = True
        response.message = "Landing command accepted"
        return response

    def _handle_set_control_mode(self, request, response):
        if request.mode == SetControlMode.Request.HOLD:
            hold = self._current_position()
            if hold is None:
                return self._reject(response, "Valid local position required")
            self.hold_setpoint = hold
            self.setpoint = None
            self.last_setpoint_time = None
            self.stale_since = time.monotonic()
            self.offboard_requested = True
            response.accepted = True
            response.message = "Offboard hold enabled"
            return response

        if request.mode != SetControlMode.Request.OFFBOARD_POSITION:
            return self._reject(response, "Unsupported control mode")
        if self.landing_latched:
            if not self._is_landed():
                return self._reject(response, "Landing is latched")
            self.landing_latched = False
            self.get_logger().info(
                "Landing latch cleared by explicit offboard request"
            )
        if not self._setpoint_is_fresh(time.monotonic()):
            return self._reject(response, "Fresh setpoint required")
        if self._current_position() is None:
            return self._reject(response, "Valid local position required")

        self.offboard_requested = True
        self._request_offboard_mode()
        response.accepted = True
        response.message = "Offboard position mode requested"
        return response

    def _stream_setpoint(self, msg: Optional[PositionSetpoint]):
        if msg is None:
            return
        yaw = float(msg.yaw) if msg.yaw_valid else math.nan
        self._stream_position(
            float(msg.position.x),
            float(msg.position.y),
            float(msg.position.z),
            yaw,
        )

    def _stream_position(self, x: float, y: float, z: float, yaw: float):
        self._publish_offboard_control_mode()
        msg = TrajectorySetpoint()
        msg.timestamp = self._timestamp_us()
        msg.position = [x, y, z]
        msg.velocity = [math.nan, math.nan, math.nan]
        msg.acceleration = [math.nan, math.nan, math.nan]
        msg.jerk = [math.nan, math.nan, math.nan]
        msg.yaw = yaw
        msg.yawspeed = math.nan
        self.trajectory_setpoint_pub.publish(msg)
        self._request_offboard_mode()

    def _latch_landing(self, reason: str):
        if not self.landing_latched:
            self.get_logger().error(f"Landing latched: {reason}")
        self.landing_latched = True
        self.offboard_requested = False
        self.setpoint = None
        self.hold_setpoint = None
        self._request_land()

    def _request_land(self):
        if self._rate_limited("land", 1.0):
            return
        self._publish_vehicle_command(VehicleCommand.VEHICLE_CMD_NAV_LAND)

    def _request_offboard_mode(self):
        if self._in_offboard_mode() or self._rate_limited("offboard", 1.0):
            return
        self._publish_vehicle_command(
            VehicleCommand.VEHICLE_CMD_DO_SET_MODE,
            param1=self.CUSTOM_MAIN_MODE_PARAM,
            param2=self.OFFBOARD_MODE_PARAM,
        )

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

    def _publish_vehicle_state(self, now: float):
        msg = VehicleState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "local_ned"
        msg.connected = self._connected(now)
        msg.armed = self._is_armed()
        msg.landed = self._is_landed()
        msg.offboard_enabled = self._in_offboard_mode()
        msg.failsafe = bool(self.vehicle_status and self.vehicle_status.failsafe)
        msg.preflight_checks_pass = self._preflight_checks_pass()
        msg.local_position_valid = self._current_position() is not None
        msg.nav_state = int(self.vehicle_status.nav_state) if self.vehicle_status else 0

        position = self._current_position()
        if position is None:
            position = (math.nan, math.nan, math.nan)
        msg.position.x, msg.position.y, msg.position.z = position
        if self.local_position is None:
            msg.velocity.x = msg.velocity.y = msg.velocity.z = math.nan
        else:
            msg.velocity.x = float(self.local_position.vx)
            msg.velocity.y = float(self.local_position.vy)
            msg.velocity.z = float(self.local_position.vz)

        msg.battery_connected = self.battery_connected
        msg.battery_percentage = float(self.battery_percentage)
        msg.battery_warning = int(self.battery_warning)
        msg.status_age_sec = self._age(now, self.last_status_time)
        msg.position_age_sec = self._age(now, self.last_position_time)
        msg.land_detected_age_sec = self._age(now, self.last_land_time)
        self.vehicle_state_pub.publish(msg)

    def _publish_vehicle_command(self, command: int, param1=0.0, param2=0.0):
        msg = VehicleCommand()
        msg.timestamp = self._timestamp_us()
        msg.param1 = float(param1)
        msg.param2 = float(param2)
        msg.command = int(command)
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        self.vehicle_command_pub.publish(msg)

    def _vehicle_status_cb(self, msg):
        self.vehicle_status = msg
        self.last_status_time = time.monotonic()

    def _local_position_cb(self, msg):
        self.local_position = msg
        self.last_position_time = time.monotonic()

    def _land_detected_cb(self, msg):
        self.land_detected = msg
        self.last_land_time = time.monotonic()

    def _battery_percentage_cb(self, msg):
        self.battery_percentage = max(0.0, min(1.0, float(msg.data)))
        if self.battery_percentage <= 0.15:
            self.battery_warning = 2
        elif self.battery_percentage <= 0.30:
            self.battery_warning = 1
        else:
            self.battery_warning = 0

    def _battery_connected_cb(self, msg):
        self.battery_connected = bool(msg.data)

    def _connected(self, now=None):
        now = time.monotonic() if now is None else now
        return telemetry_connected(
            now=now,
            last_status_time=self.last_status_time,
            last_position_time=self.last_position_time,
            last_land_time=self.last_land_time,
            vehicle_status_timeout_sec=self.vehicle_status_timeout_sec,
            position_timeout_sec=self.vehicle_state_timeout_sec,
            land_detected_timeout_sec=self.land_detected_timeout_sec,
        )

    def _current_position(self):
        if self.local_position is None:
            return None
        if not (self.local_position.xy_valid and self.local_position.z_valid):
            return None
        return (
            float(self.local_position.x),
            float(self.local_position.y),
            float(self.local_position.z),
        )

    def _setpoint_is_fresh(self, now):
        return (
            self.setpoint is not None
            and self.last_setpoint_time is not None
            and now - self.last_setpoint_time <= self.setpoint_timeout_sec
        )

    def _is_armed(self):
        return bool(
            self.vehicle_status
            and self.vehicle_status.arming_state
            == VehicleStatus.ARMING_STATE_ARMED
        )

    def _is_landed(self):
        return bool(self.land_detected and self.land_detected.landed)

    def _in_offboard_mode(self):
        return bool(
            self.vehicle_status
            and self.vehicle_status.nav_state
            == VehicleStatus.NAVIGATION_STATE_OFFBOARD
        )

    def _preflight_checks_pass(self):
        return bool(
            self.vehicle_status and self.vehicle_status.pre_flight_checks_pass
        )

    def _rate_limited(self, command, interval):
        now = time.monotonic()
        last = self.last_command_times.get(command, 0.0)
        if now - last < interval:
            return True
        self.last_command_times[command] = now
        return False

    @staticmethod
    def _age(now, timestamp):
        return float("inf") if timestamp is None else float(now - timestamp)

    @staticmethod
    def _reject(response, message):
        response.accepted = False
        response.message = message
        return response

    def _timestamp_us(self):
        return int(self.get_clock().now().nanoseconds / 1000)


def main(args=None):
    rclpy.init(args=args)
    node = FlightControllerBridge()
    rclpy.spin(node)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == "__main__":
    main()
