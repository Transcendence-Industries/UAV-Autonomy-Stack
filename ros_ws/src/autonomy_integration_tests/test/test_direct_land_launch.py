import unittest

import launch_testing
import pytest
import rclpy
from autonomy_integration_tests.integration_client import IntegrationClient

from launch_helpers import system_test_description


@pytest.mark.launch_test
def generate_test_description():
    return system_test_description()


class TestDirectLand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def test_direct_critical_land_bypasses_mission(self):
        client = IntegrationClient()
        try:
            client.wait_for(
                lambda: client.vehicle_state is not None
                and client.vehicle_state.connected,
                description="connected vehicle",
            )
            client.publish_critical_land("integration_direct_land")
            client.wait_for(
                client.has_land_command,
                description="direct PX4 land command",
            )
        finally:
            client.destroy_node()


@launch_testing.post_shutdown_test()
class TestProcessesExit(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(
            proc_info, allowable_exit_codes=[0, -2]
        )
