import time

import rclpy
from autonomy_interfaces.msg import (
    MissionStatus,
    SafetyDirective,
    SafetyStatus,
    VehicleState,
)
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)

from autonomy_support.safety_policy import safety_reasons, safety_response


class SafetyManager(Node):
    ACTIVE_STATES = {
        MissionStatus.ARMING,
        MissionStatus.TAKEOFF,
        MissionStatus.WAYPOINT_MISSION,
        MissionStatus.PAUSED,
        MissionStatus.LANDING,
        MissionStatus.DISARMING,
        MissionStatus.FAILSAFE,
        MissionStatus.RETURN_HOME,
    }
    GEOFENCE_STATES = {
        MissionStatus.WAYPOINT_MISSION,
        MissionStatus.PAUSED,
        MissionStatus.RETURN_HOME,
    }

    def __init__(self):
        super().__init__("safety_manager")
        self.declare_parameter("vehicle_state_timeout_sec", 0.5)
        self.declare_parameter("geofence_enabled", False)
        self.declare_parameter("geofence_max_radius_m", 0.0)
        self.declare_parameter("geofence_min_altitude_m", 0.0)
        self.declare_parameter("geofence_max_altitude_m", 0.0)
        self.declare_parameter("battery_low_threshold", 0.0)
        self.declare_parameter("battery_critical_threshold", 0.0)
        self.vehicle_state_timeout_sec = float(
            self.get_parameter("vehicle_state_timeout_sec").value
        )
        self.geofence_enabled = bool(
            self.get_parameter("geofence_enabled").value
        )
        self.geofence_max_radius_m = float(
            self.get_parameter("geofence_max_radius_m").value
        )
        self.geofence_min_altitude_m = float(
            self.get_parameter("geofence_min_altitude_m").value
        )
        self.geofence_max_altitude_m = float(
            self.get_parameter("geofence_max_altitude_m").value
        )
        self.battery_low_threshold = float(
            self.get_parameter("battery_low_threshold").value
        )
        self.battery_critical_threshold = float(
            self.get_parameter("battery_critical_threshold").value
        )
        self.vehicle_state = None
        self.mission_status = None
        self.last_vehicle_state_time = None

        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        self.status_pub = self.create_publisher(
            SafetyStatus, "safety/status", qos
        )
        self.directive_pub = self.create_publisher(
            SafetyDirective, "safety/directive", qos
        )
        self.create_subscription(
            VehicleState, "vehicle/state", self._vehicle_state_cb, qos
        )
        self.create_subscription(
            MissionStatus, "mission/status", self._mission_status_cb, qos
        )
        self.create_timer(0.5, self._evaluate)

    def _evaluate(self):
        reasons = self._active_reasons()
        active_flight = bool(
            self.mission_status
            and self.mission_status.state in self.ACTIVE_STATES
        )
        severity, action = safety_response(reasons, active_flight)

        status = SafetyStatus()
        status.header.stamp = self.get_clock().now().to_msg()
        status.severity = (
            SafetyStatus.CRITICAL if severity == "critical"
            else SafetyStatus.WARNING if severity == "warning"
            else SafetyStatus.NOMINAL
        )
        status.healthy = not reasons
        status.active_reasons = reasons
        self.status_pub.publish(status)

        directive = SafetyDirective()
        directive.header.stamp = status.header.stamp
        if action == "land":
            directive.action = SafetyDirective.LAND
        elif action == "return_home":
            directive.action = SafetyDirective.RETURN_HOME
        else:
            directive.action = SafetyDirective.NONE
        directive.severity = (
            SafetyDirective.CRITICAL if severity == "critical"
            else SafetyDirective.WARNING if severity == "warning"
            else SafetyDirective.NOMINAL
        )
        directive.reason = ",".join(reasons)
        self.directive_pub.publish(directive)

    def _active_reasons(self):
        now = time.monotonic()
        fresh = bool(
            self.last_vehicle_state_time is not None
            and now - self.last_vehicle_state_time
            <= self.vehicle_state_timeout_sec
        )
        home_position = (
            self.mission_status.home_position
            if self.mission_status
            and self.mission_status.home_position_valid
            else None
        )
        geofence_enabled = bool(
            self.geofence_enabled
            and self.mission_status
            and self.mission_status.state in self.GEOFENCE_STATES
        )
        return safety_reasons(
            self.vehicle_state,
            fresh,
            home_position=home_position,
            geofence_enabled=geofence_enabled,
            geofence_max_radius_m=self.geofence_max_radius_m,
            geofence_min_altitude_m=self.geofence_min_altitude_m,
            geofence_max_altitude_m=self.geofence_max_altitude_m,
            battery_low_threshold=self.battery_low_threshold,
            battery_critical_threshold=self.battery_critical_threshold,
        )

    def _vehicle_state_cb(self, msg):
        self.vehicle_state = msg
        self.last_vehicle_state_time = time.monotonic()

    def _mission_status_cb(self, msg):
        self.mission_status = msg


def main(args=None):
    rclpy.init(args=args)
    node = SafetyManager()
    rclpy.spin(node)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
