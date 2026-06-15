import unittest

import launch_testing
import pytest
import rclpy
from autonomy_interfaces.msg import MissionStatus
from autonomy_integration_tests.integration_client import IntegrationClient

from launch_helpers import system_test_description


@pytest.mark.launch_test
def generate_test_description():
    return system_test_description("integration_uav")


class TestNamespace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def test_namespaced_project_interfaces(self):
        client = IntegrationClient(namespace="integration_uav")
        try:
            client.wait_for_state(MissionStatus.READY)
            topics = dict(client.get_topic_names_and_types())
            services = dict(client.get_service_names_and_types())
            self.assertIn("/integration_uav/mission/status", topics)
            self.assertIn("/integration_uav/vehicle/state", topics)
            self.assertIn("/integration_uav/mission/start", services)
            self.assertIn("/fmu/in/vehicle_command", topics)
            self.assertNotIn(
                "/integration_uav/fmu/in/vehicle_command", topics
            )
            self.assertTrue(
                client.call_mission("start", "namespace_test").accepted
            )
        finally:
            client.destroy_node()


@launch_testing.post_shutdown_test()
class TestProcessesExit(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(
            proc_info, allowable_exit_codes=[0, -2]
        )
