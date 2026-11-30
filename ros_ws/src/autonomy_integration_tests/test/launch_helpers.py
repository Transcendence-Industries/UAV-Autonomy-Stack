from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import launch_testing.actions
import os


def system_test_description(
    namespace="", mission_config_filename="mission.test.yaml", *, ground_z=0.0
):
    test_share = get_package_share_directory("autonomy_integration_tests")
    support_share = get_package_share_directory("autonomy_support")
    system_launch = os.path.join(
        support_share, "launch", "autonomy_system.launch.py"
    )
    system_config = os.path.join(test_share, "config", "system.test.yaml")
    mission_config = os.path.join(test_share, "config", mission_config_filename)

    fake_px4 = Node(
        package="autonomy_integration_tests",
        executable="fake_px4",
        name="fake_px4",
        namespace=namespace,
        output="screen",
        parameters=[{"ground_z": ground_z}],
    )
    system = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(system_launch),
        launch_arguments={
            "namespace": namespace,
            "system_config": system_config,
            "mission_config": mission_config,
        }.items(),
    )
    return LaunchDescription(
        [fake_px4, system, launch_testing.actions.ReadyToTest()]
    )
