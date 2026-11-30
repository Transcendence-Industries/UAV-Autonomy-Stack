import math

import numpy as np
import pytest
from geometry_msgs.msg import Quaternion

from flight_controller_bridge.localization import baseline_odometry, covariance, frame_id


@pytest.mark.parametrize(
    ("px4_attitude", "expected_attitude", "expected_velocity"),
    [
        (
            (1.0, 0.0, 0.0, 0.0),
            (0.0, 0.0, math.sqrt(0.5), math.sqrt(0.5)),
            (3.0, -4.0, 5.0),
        ),
        (
            (math.sqrt(0.5), 0.0, 0.0, math.sqrt(0.5)),
            (0.0, 0.0, 0.0, 1.0),
            (4.0, 3.0, 5.0),
        ),
        (
            (math.sqrt(0.5), math.sqrt(0.5), 0.0, 0.0),
            (0.5, 0.5, 0.5, 0.5),
            (3.0, 5.0, 4.0),
        ),
    ],
)
def test_baseline_uses_enu_pose_and_flu_twist(
    px4_attitude, expected_attitude, expected_velocity
):
    position, attitude, linear, angular, _ = baseline_odometry(
        (1.0, 2.0, -5.0), px4_attitude, (3.0, 4.0, -5.0), (0.1, 0.2, 0.3)
    )
    assert position == (2.0, 1.0, 5.0)
    assert attitude == pytest.approx(expected_attitude)
    assert linear == pytest.approx(expected_velocity)
    assert angular == (0.1, -0.2, -0.3)


def test_baseline_rejects_nonfinite_position_and_invalid_attitude():
    args = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
    assert baseline_odometry((math.nan, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0), *args) is None
    assert baseline_odometry((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), *args) is None


def test_numpy_attitude_can_be_assigned_to_ros_quaternion():
    attitude = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    zero = (0.0, 0.0, 0.0)
    _, orientation, _, _, _ = baseline_odometry(zero, attitude, zero, zero)

    quaternion = Quaternion()
    quaternion.x, quaternion.y, quaternion.z, quaternion.w = orientation

    assert (quaternion.x, quaternion.y, quaternion.z, quaternion.w) == pytest.approx(
        (0.0, 0.0, math.sqrt(0.5), math.sqrt(0.5))
    )


def test_covariance_rotates_variance_to_the_output_frame():
    _, _, _, _, rotation = baseline_odometry(
        (0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
    )
    values = covariance(
        (4.0, 9.0, 16.0), (1.0, 2.0, math.nan), linear_rotation=rotation.T
    )
    matrix = np.array(values).reshape((6, 6))
    np.testing.assert_allclose(
        matrix, np.diag([9.0, 4.0, 16.0, 1.0, 2.0, 1e6]), atol=1e-12
    )


def test_frame_id_respects_the_node_namespace():
    assert frame_id("/", "odom") == "odom"
    assert frame_id("/fleet/uav1", "odom") == "fleet/uav1/odom"
