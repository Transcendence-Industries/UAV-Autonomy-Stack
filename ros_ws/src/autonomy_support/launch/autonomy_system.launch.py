from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, PushRosNamespace
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    namespace = LaunchConfiguration("namespace")
    system_config = PathJoinSubstitution(
        [FindPackageShare("autonomy_support"), "config", "system.yaml"]
    )
    mission_config = PathJoinSubstitution(
        [FindPackageShare("mission_manager"), "configs", "mission.yaml"]
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("namespace", default_value=""),
            PushRosNamespace(namespace),
            Node(
                package="flight_controller_bridge",
                executable="flight_controller_bridge",
                name="flight_controller_bridge",
                output="screen",
                parameters=[system_config],
            ),
            Node(
                package="mission_manager",
                executable="mission_manager_node",
                name="mission_manager",
                output="screen",
                parameters=[
                    system_config,
                    {"mission_config": mission_config},
                ],
            ),
            Node(
                package="autonomy_support",
                executable="safety_manager",
                name="safety_manager",
                output="screen",
                parameters=[system_config],
            ),
            Node(
                package="autonomy_support",
                executable="telemetry_node",
                name="telemetry_node",
                output="screen",
            ),
            Node(
                package="autonomy_support",
                executable="visualization_node",
                name="visualization_node",
                output="screen",
                parameters=[system_config],
            ),
        ]
    )
