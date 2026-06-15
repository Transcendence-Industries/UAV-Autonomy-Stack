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


class TestAbort(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def test_abort_lands(self):
        client = IntegrationClient()
        try:
            client.wait_for_state(MissionStatus.READY)
            self.assertTrue(
                client.call_mission("start", "abort_setup").accepted
            )
            client.wait_for_state(MissionStatus.WAYPOINT_MISSION)
            self.assertTrue(
                client.call_mission("abort", "integration_abort").accepted
            )
            client.wait_for_state(MissionStatus.FAILSAFE)
            client.wait_for(
                client.has_land_command,
                description="PX4 land command after abort",
            )
        finally:
            client.destroy_node()


@launch_testing.post_shutdown_test()
class TestProcessesExit(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(
            proc_info, allowable_exit_codes=[0, -2]
        )
