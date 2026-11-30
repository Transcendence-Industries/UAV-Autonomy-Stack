import rclpy
from autonomy_interfaces.msg import PositionSetpoint, VehicleState
from flight_controller_bridge.localization import frame_id, ned_to_enu
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry, Path
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray


class VisualizationNode(Node):
    LOCAL_ENU_FRAME = "local_enu"

    def __init__(self):
        super().__init__("visualization_node")
        self.declare_parameter("localization", False)
        localization = self.get_parameter("localization").value
        self.display_frame = (
            frame_id(self.get_namespace(), "odom")
            if localization
            else self.LOCAL_ENU_FRAME
        )
        self.path = Path()
        self.path.header.frame_id = self.display_frame
        self.latest_vehicle = None
        self.path_pub = self.create_publisher(
            Path, "visualization/path", 1
        )
        self.marker_pub = self.create_publisher(
            MarkerArray, "visualization/markers", 1
        )
        self.create_subscription(
            PositionSetpoint,
            "vehicle/position_setpoint",
            self._setpoint_cb,
            10,
        )
        if localization:
            self.create_subscription(
                Odometry, "localization/odom", self._odometry_cb, 10
            )
        else:
            self.create_subscription(
                VehicleState, "vehicle/state", self._vehicle_cb, 10
            )
            self.create_timer(0.5, self._publish_markers)

    def _setpoint_cb(self, msg):
        pose = PoseStamped()
        pose.header.stamp = msg.header.stamp
        pose.header.frame_id = self.display_frame
        pose.pose.position.x, pose.pose.position.y, pose.pose.position.z = ned_to_enu(
            msg.position.x, msg.position.y, msg.position.z
        )
        pose.pose.orientation.w = 1.0
        if (
            not self.path.poses
            or self._different_position(self.path.poses[-1], pose)
        ):
            self.path.poses.append(pose)
            self.path.header.stamp = self.get_clock().now().to_msg()
            self.path_pub.publish(self.path)

    def _vehicle_cb(self, msg):
        self.latest_vehicle = msg

    def _odometry_cb(self, msg):
        marker = self._vehicle_marker(msg.header.stamp, Marker.ARROW)
        marker.pose = msg.pose.pose
        marker.scale.x = 0.8
        marker.scale.y = marker.scale.z = 0.2
        marker.lifetime.nanosec = 500_000_000
        self.marker_pub.publish(MarkerArray(markers=[marker]))

    def _publish_markers(self):
        if self.latest_vehicle is None:
            return
        marker = self._vehicle_marker(
            self.get_clock().now().to_msg(), Marker.SPHERE
        )
        position = self.latest_vehicle.position
        marker_position = marker.pose.position
        marker_position.x, marker_position.y, marker_position.z = ned_to_enu(
            position.x, position.y, position.z
        )
        self.marker_pub.publish(MarkerArray(markers=[marker]))

    def _vehicle_marker(self, stamp, marker_type):
        marker = Marker()
        marker.header.stamp = stamp
        marker.header.frame_id = self.display_frame
        marker.ns = "vehicle"
        marker.id = 0
        marker.type = marker_type
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        marker.scale.x = marker.scale.y = marker.scale.z = 0.5
        marker.color.a = 1.0
        marker.color.g = 1.0
        return marker

    @staticmethod
    def _different_position(left, right):
        return any(
            abs(a - b) > 1e-3
            for a, b in (
                (left.pose.position.x, right.pose.position.x),
                (left.pose.position.y, right.pose.position.y),
                (left.pose.position.z, right.pose.position.z),
            )
        )


def main(args=None):
    rclpy.init(args=args)
    node = VisualizationNode()
    rclpy.spin(node)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
