import math

import rclpy
from geometry_msgs.msg import Point
from px4_msgs.msg import (
    TrajectorySetpoint,
    VehicleCommand,
    VehicleLandDetected,
    VehicleLocalPosition,
    VehicleStatus,
)
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)
from std_msgs.msg import Bool


class FakePx4(Node):
    def __init__(self):
        super().__init__("fake_px4")
        self.ground_z = self.declare_parameter("ground_z", 0.0).value
        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        self.status_pub = self.create_publisher(
            VehicleStatus, "/fmu/out/vehicle_status_v1", qos
        )
        self.position_pub = self.create_publisher(
            VehicleLocalPosition,
            "/fmu/out/vehicle_local_position_v1",
            qos,
        )
        self.land_pub = self.create_publisher(
            VehicleLandDetected, "/fmu/out/vehicle_land_detected", qos
        )
        self.create_subscription(
            VehicleCommand,
            "/fmu/in/vehicle_command",
            self._command_cb,
            qos,
        )
        self.create_subscription(
            TrajectorySetpoint,
            "/fmu/in/trajectory_setpoint",
            self._setpoint_cb,
            qos,
        )
        self.create_subscription(
            Bool, "test/fake_px4/failsafe", self._failsafe_cb, 1
        )
        self.create_subscription(
            Bool, "test/fake_px4/position_valid", self._position_valid_cb, 1
        )
        self.create_subscription(
            Bool, "test/fake_px4/telemetry", self._telemetry_cb, 1
        )
        self.create_subscription(
            Point, "test/fake_px4/position", self._position_cb, 1
        )

        self.armed = False
        self.offboard = False
        self.failsafe = False
        self.position_valid = True
        self.telemetry_enabled = True
        self.landing = False
        self.position = [0.0, 0.0, self.ground_z]
        self.target = list(self.position)
        self.create_timer(0.05, self._tick)

    def _command_cb(self, msg):
        if msg.command == VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM:
            self.armed = (
                int(msg.param1) == VehicleCommand.ARMING_ACTION_ARM
            )
        elif msg.command == VehicleCommand.VEHICLE_CMD_DO_SET_MODE:
            self.offboard = True
        elif msg.command == VehicleCommand.VEHICLE_CMD_NAV_LAND:
            self.landing = True
            self.target = [self.position[0], self.position[1], self.ground_z]

    def _setpoint_cb(self, msg):
        if self.landing:
            return
        if all(math.isfinite(value) for value in msg.position):
            self.target = [float(value) for value in msg.position]

    def _failsafe_cb(self, msg):
        self.failsafe = bool(msg.data)

    def _position_valid_cb(self, msg):
        self.position_valid = bool(msg.data)

    def _telemetry_cb(self, msg):
        self.telemetry_enabled = bool(msg.data)

    def _position_cb(self, msg):
        self.position = [float(msg.x), float(msg.y), float(msg.z)]
        self.target = list(self.position)

    def _tick(self):
        self._move_toward_target(0.08)
        landed = self.position[2] > self.ground_z - 0.05
        if self.landing and landed:
            self.position[2] = self.ground_z
            self.offboard = False

        if not self.telemetry_enabled:
            return

        status = VehicleStatus()
        status.timestamp = self._timestamp_us()
        status.arming_state = (
            VehicleStatus.ARMING_STATE_ARMED
            if self.armed
            else VehicleStatus.ARMING_STATE_DISARMED
        )
        status.nav_state = (
            VehicleStatus.NAVIGATION_STATE_OFFBOARD if self.offboard else 0
        )
        status.failsafe = self.failsafe
        status.pre_flight_checks_pass = True
        self.status_pub.publish(status)

        position = VehicleLocalPosition()
        position.timestamp = status.timestamp
        position.xy_valid = self.position_valid
        position.z_valid = self.position_valid
        position.v_xy_valid = self.position_valid
        position.v_z_valid = self.position_valid
        position.x, position.y, position.z = self.position
        position.vx = position.vy = position.vz = 0.0
        self.position_pub.publish(position)

        land = VehicleLandDetected()
        land.timestamp = status.timestamp
        land.landed = landed
        self.land_pub.publish(land)

    def _move_toward_target(self, maximum_step):
        delta = [
            self.target[index] - self.position[index] for index in range(3)
        ]
        distance = math.sqrt(sum(value * value for value in delta))
        if distance <= maximum_step or distance == 0.0:
            self.position = list(self.target)
            return
        scale = maximum_step / distance
        self.position = [
            self.position[index] + delta[index] * scale for index in range(3)
        ]

    def _timestamp_us(self):
        return int(self.get_clock().now().nanoseconds / 1000)


def main(args=None):
    rclpy.init(args=args)
    node = FakePx4()
    rclpy.spin(node)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == "__main__":
    main()
