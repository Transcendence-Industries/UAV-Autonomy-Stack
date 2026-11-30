import statistics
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


class TestMissionWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.client = IntegrationClient()

    def tearDown(self):
        self.client.destroy_node()

    def test_complete_pause_resume_mission(self):
        self.client.wait_for_state(MissionStatus.READY)
        self.client.mission_status_times.clear()
        self.client.wait_for(
            lambda: len(self.client.mission_status_times) >= 5,
            timeout=4.0,
            description="steady mission status samples",
        )
        self._assert_rate(
            self.client.mission_status_times,
            1.5,
            2.5,
        )
        response = self.client.call_mission("start", "integration_baseline")
        self.assertTrue(response.accepted)

        self.client.wait_for_state(MissionStatus.WAYPOINT_MISSION)
        waypoint_index = self.client.mission_status.current_waypoint_index
        response = self.client.call_mission("pause", "integration_pause")
        self.assertTrue(response.accepted)
        self.client.wait_for_state(MissionStatus.PAUSED)
        paused_position = (
            self.client.vehicle_state.position.x,
            self.client.vehicle_state.position.y,
            self.client.vehicle_state.position.z,
        )
        self.client.wait_for(
            lambda: len(self.client.setpoints) >= 5,
            description="paused hold setpoints",
        )
        current_position = (
            self.client.vehicle_state.position.x,
            self.client.vehicle_state.position.y,
            self.client.vehicle_state.position.z,
        )
        self.assertLess(
            sum(abs(a - b) for a, b in zip(paused_position, current_position)),
            0.25,
        )

        response = self.client.call_mission("resume", "integration_resume")
        self.assertTrue(response.accepted)
        self.client.wait_for_state(MissionStatus.WAYPOINT_MISSION)
        self.assertEqual(
            self.client.mission_status.current_waypoint_index, waypoint_index
        )
        self.client.wait_for_state(MissionStatus.COMPLETE, timeout=30.0)

        waypoint_events = [
            event
            for event in self.client.events
            if event.event_type == "waypoint_reached"
        ]
        self.assertEqual(len(waypoint_events), 3)
        self.assertIsNotNone(self.client.diagnostics)
        self.assertIsNotNone(self.client.path)
        self.assertIsNotNone(self.client.markers)
        self.assertEqual(self.client.path.header.frame_id, "local_enu")
        self.assertTrue(self.client.path.poses)
        for pose in self.client.path.poses:
            self.assertEqual(pose.header.frame_id, "local_enu")
        for marker in self.client.markers.markers:
            self.assertEqual(marker.header.frame_id, "local_enu")

        self._assert_rate(self.client.vehicle_state_times, 8.0, 12.0)
        self._assert_rate(self.client.safety_status_times, 1.5, 2.5)

    def _assert_rate(
        self, samples, minimum, maximum, ignore_intervals_below=0.0
    ):
        recent = samples[-20:]
        self.assertGreaterEqual(len(recent), 4)
        intervals = [
            right - left
            for left, right in zip(recent, recent[1:])
            if right - left >= ignore_intervals_below
        ]
        self.assertGreaterEqual(len(intervals), 3)
        rate = 1.0 / statistics.median(intervals)
        self.assertGreaterEqual(rate, minimum)
        self.assertLessEqual(rate, maximum)


@launch_testing.post_shutdown_test()
class TestProcessesExit(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(
            proc_info, allowable_exit_codes=[0, -2]
        )
