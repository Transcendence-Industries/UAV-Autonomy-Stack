from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, PushRosNamespace
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    namespace = LaunchConfiguration("namespace")
    default_system_config = PathJoinSubstitution(
        [FindPackageShare("autonomy_support"), "config", "system.yaml"]
    )
    default_mission_config = PathJoinSubstitution(
        [FindPackageShare("mission_manager"), "configs", "mission.yaml"]
    )
    system_config = LaunchConfiguration("system_config")
    mission_config = LaunchConfiguration("mission_config")
    localization = ParameterValue(
        LaunchConfiguration("localization"), value_type=bool
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("namespace", default_value=""),
            DeclareLaunchArgument("localization", default_value="false"),
            DeclareLaunchArgument(
                "system_config", default_value=default_system_config
            ),
            DeclareLaunchArgument(
                "mission_config", default_value=default_mission_config
            ),
            PushRosNamespace(namespace),
            Node(
                package="flight_controller_bridge",
                executable="flight_controller_bridge",
                name="flight_controller_bridge",
                output="screen",
                parameters=[system_config, {"localization": localization}],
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
                parameters=[{"localization": localization}],
            ),
        ]
    )
