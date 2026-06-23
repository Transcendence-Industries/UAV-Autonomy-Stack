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
from autonomy_interfaces.srv import MissionCommand
from diagnostic_msgs.msg import DiagnosticArray
from geometry_msgs.msg import Point
from nav_msgs.msg import Path
from px4_msgs.msg import VehicleCommand
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)
from std_msgs.msg import Bool, Float32
from visualization_msgs.msg import MarkerArray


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


class IntegrationClient(Node):
    def __init__(self, namespace=""):
        super().__init__("integration_test_client", namespace=namespace)
        self.mission_status = None
        self.vehicle_state = None
        self.safety_status = None
        self.diagnostics = None
        self.path = None
        self.markers = None
        self.setpoints = []
        self.events = []
        self.vehicle_commands = []
        self.vehicle_state_times = []
        self.mission_status_times = []
        self.safety_status_times = []

        self.create_subscription(
            MissionStatus, "mission/status", self._mission_cb, STATE_QOS
        )
        self.create_subscription(
            VehicleState, "vehicle/state", self._vehicle_cb, STATE_QOS
        )
        self.create_subscription(
            SafetyStatus, "safety/status", self._safety_cb, STATE_QOS
        )
        self.create_subscription(
            MissionEvent, "mission/events", self.events.append, 50
        )
        self.create_subscription(
            PositionSetpoint,
            "vehicle/position_setpoint",
            self.setpoints.append,
            10,
        )
        self.create_subscription(
            DiagnosticArray,
            "telemetry/diagnostics",
            self._diagnostics_cb,
            10,
        )
        self.create_subscription(Path, "visualization/path", self._path_cb, 10)
        self.create_subscription(
            MarkerArray, "visualization/markers", self._markers_cb, 10
        )
        self.create_subscription(
            VehicleCommand,
            "/fmu/in/vehicle_command",
            self.vehicle_commands.append,
            PX4_QOS,
        )

        self.failsafe_pub = self.create_publisher(
            Bool, "test/fake_px4/failsafe", 1
        )
        self.position_valid_pub = self.create_publisher(
            Bool, "test/fake_px4/position_valid", 1
        )
        self.telemetry_pub = self.create_publisher(
            Bool, "test/fake_px4/telemetry", 1
        )
        self.fake_position_pub = self.create_publisher(
            Point, "test/fake_px4/position", 1
        )
        self.battery_percentage_pub = self.create_publisher(
            Float32, "simulation/battery_percentage", 1
        )
        self.battery_connected_pub = self.create_publisher(
            Bool, "simulation/battery_connected", 1
        )
        self.directive_pub = self.create_publisher(
            SafetyDirective, "safety/directive", STATE_QOS
        )

    def wait_for(self, predicate, timeout=10.0, description="condition"):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.05)
            if predicate():
                return
        raise AssertionError(f"Timed out waiting for {description}")

    def wait_for_state(self, state, timeout=15.0):
        self.wait_for(
            lambda: self.mission_status is not None
            and self.mission_status.state == state,
            timeout,
            f"mission state {state}",
        )

    def call_mission(self, command, reason):
        client = self.create_client(MissionCommand, f"mission/{command}")
        assert client.wait_for_service(timeout_sec=5.0), (
            f"mission/{command} service unavailable"
        )
        request = MissionCommand.Request()
        request.reason = reason
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)
        assert future.done(), f"mission/{command} timed out"
        return future.result()

    def publish_bool(self, publisher, value):
        msg = Bool()
        msg.data = value
        publisher.publish(msg)
        rclpy.spin_once(self, timeout_sec=0.1)

    def publish_battery_percentage(self, value):
        msg = Float32()
        msg.data = float(value)
        self.battery_percentage_pub.publish(msg)
        rclpy.spin_once(self, timeout_sec=0.1)

    def publish_fake_position(self, x, y, z):
        msg = Point()
        msg.x = float(x)
        msg.y = float(y)
        msg.z = float(z)
        self.fake_position_pub.publish(msg)
        rclpy.spin_once(self, timeout_sec=0.1)

    def publish_critical_land(self, reason):
        msg = SafetyDirective()
        msg.action = SafetyDirective.LAND
        msg.severity = SafetyDirective.CRITICAL
        msg.reason = reason
        self.directive_pub.publish(msg)

    def has_land_command(self):
        return any(
            msg.command == VehicleCommand.VEHICLE_CMD_NAV_LAND
            for msg in self.vehicle_commands
        )

    def _mission_cb(self, msg):
        self.mission_status = msg
        self.mission_status_times.append(time.monotonic())

    def _vehicle_cb(self, msg):
        self.vehicle_state = msg
        self.vehicle_state_times.append(time.monotonic())

    def _safety_cb(self, msg):
        self.safety_status = msg
        self.safety_status_times.append(time.monotonic())

    def _diagnostics_cb(self, msg):
        self.diagnostics = msg

    def _path_cb(self, msg):
        self.path = msg

    def _markers_cb(self, msg):
        self.markers = msg
