import unittest

import launch_testing
import pytest
import rclpy
from autonomy_interfaces.msg import MissionStatus
from autonomy_integration_tests.integration_client import IntegrationClient

from launch_helpers import system_test_description


GROUND_Z = -0.4
MISSION_Z = GROUND_Z - 1.0


@pytest.mark.launch_test
def generate_test_description():
    return system_test_description(ground_z=GROUND_Z)


class TestLowBattery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def test_persistent_low_battery_returns_home_and_disarms(self):
        client = IntegrationClient()
        try:
            client.wait_for_state(MissionStatus.READY)
            self.assertTrue(
                client.call_mission("start", "low_battery_setup").accepted
            )
            client.wait_for_state(MissionStatus.WAYPOINT_MISSION)
            self.assertTrue(client.mission_status.home_position_valid)
            self.assertAlmostEqual(
                client.mission_status.home_position.z, GROUND_Z
            )
            client.wait_for(
                lambda: any(
                    abs(setpoint.position.z - MISSION_Z) < 1e-6
                    for setpoint in client.setpoints
                ),
                description="takeoff setpoint relative to home",
            )
            client.setpoints.clear()
            client.publish_battery_percentage(0.25)
            client.wait_for(
                lambda: any(
                    event.to_state == "RETURN_HOME"
                    for event in client.events
                ),
                timeout=10.0,
                description="return-home after low battery",
            )
            client.wait_for(
                lambda: any(
                    abs(setpoint.position.z - MISSION_Z) < 1e-6
                    for setpoint in client.setpoints
                ),
                description="return-home setpoint relative to home",
            )
            client.wait_for_state(MissionStatus.COMPLETE)
            client.wait_for(
                lambda: client.vehicle_state is not None
                and client.vehicle_state.landed
                and not client.vehicle_state.armed
                and client.vehicle_state.battery_percentage < 0.30,
                description="landed and disarmed with the battery still low",
            )
            self.assertFalse(
                any(
                    event.from_state in {"LANDING", "DISARMING"}
                    and event.to_state == "RETURN_HOME"
                    for event in client.events
                )
            )
        finally:
            client.destroy_node()


@launch_testing.post_shutdown_test()
class TestProcessesExit(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(
            proc_info, allowable_exit_codes=[0, -2]
        )
