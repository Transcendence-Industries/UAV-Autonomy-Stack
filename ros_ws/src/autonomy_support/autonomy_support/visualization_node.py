import rclpy
from autonomy_interfaces.msg import PositionSetpoint, VehicleState
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray


class VisualizationNode(Node):
    def __init__(self):
        super().__init__("visualization_node")
        self.declare_parameter("display_frame", "map")
        self.display_frame = self.get_parameter("display_frame").value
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
        self.create_subscription(
            VehicleState, "vehicle/state", self._vehicle_cb, 10
        )
        self.create_timer(0.5, self._publish_markers)

    def _setpoint_cb(self, msg):
        pose = PoseStamped()
        pose.header.stamp = msg.header.stamp
        pose.header.frame_id = self.display_frame
        pose.pose.position.x = msg.position.y
        pose.pose.position.y = msg.position.x
        pose.pose.position.z = -msg.position.z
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

    def _publish_markers(self):
        if self.latest_vehicle is None:
            return
        marker = Marker()
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.header.frame_id = self.display_frame
        marker.ns = "vehicle"
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position.x = self.latest_vehicle.position.y
        marker.pose.position.y = self.latest_vehicle.position.x
        marker.pose.position.z = -self.latest_vehicle.position.z
        marker.pose.orientation.w = 1.0
        marker.scale.x = marker.scale.y = marker.scale.z = 0.5
        marker.color.a = 1.0
        marker.color.g = 1.0
        self.marker_pub.publish(MarkerArray(markers=[marker]))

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
