from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    mission_config = PathJoinSubstitution([
        FindPackageShare("mission_manager"),
        "configs",
        "mission.yaml",
    ])

    return LaunchDescription([
        Node(
            package="mission_manager",
            executable="mission_manager_node",
            name="mission_manager",
            output="screen",
            parameters=[
                {"mission_config": mission_config}
            ],
        )
    ])
