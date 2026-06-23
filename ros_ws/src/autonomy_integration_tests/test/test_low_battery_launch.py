import unittest

import launch_testing
import pytest
import rclpy
from autonomy_interfaces.msg import MissionStatus
from autonomy_integration_tests.integration_client import IntegrationClient

from launch_helpers import system_test_description


@pytest.mark.launch_test
def generate_test_description():
    return system_test_description()


class TestLowBattery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def test_low_battery_returns_home(self):
        client = IntegrationClient()
        try:
            client.wait_for_state(MissionStatus.READY)
            self.assertTrue(
                client.call_mission("start", "low_battery_setup").accepted
            )
            client.wait_for_state(MissionStatus.WAYPOINT_MISSION)
            client.publish_battery_percentage(0.25)
            client.wait_for(
                lambda: any(
                    event.to_state == "RETURN_HOME"
                    for event in client.events
                )
                or (
                    client.mission_status is not None
                    and client.mission_status.state
                    in {MissionStatus.RETURN_HOME, MissionStatus.LANDING}
                ),
                timeout=10.0,
                description="return-home after low battery",
            )
        finally:
            client.destroy_node()


@launch_testing.post_shutdown_test()
class TestProcessesExit(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(
            proc_info, allowable_exit_codes=[0, -2]
        )
