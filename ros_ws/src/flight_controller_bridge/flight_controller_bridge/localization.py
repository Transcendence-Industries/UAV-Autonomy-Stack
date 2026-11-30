import math

import numpy as np


def frame_id(namespace, frame):
    prefix = namespace.strip("/")
    return f"{prefix}/{frame}" if prefix else frame


def ned_to_enu(north, east, down):
    return east, north, -down


def baseline_odometry(position, attitude, velocity, angular_velocity):
    """Convert PX4 NED/FRD odometry to ROS pose and body-frame twist."""
    norm = math.hypot(*attitude)
    if not math.isfinite(norm) or norm < 1e-6 or not all(
        math.isfinite(value) for value in position
    ):
        return None

    # PX4 fixed-size arrays yield NumPy scalars, while ROS quaternion fields
    # require native Python floats.
    w, x, y, z = (float(component) / norm for component in attitude)
    # Compose NED → ENU on the world side and FLU → FRD on the body side.
    # The result is a ROS quaternion in x, y, z, w order.
    scale = math.sqrt(0.5)
    qx, qy, qz, qw = (
        (x + y) * scale,
        (x - y) * scale,
        (w - z) * scale,
        (w + z) * scale,
    )
    body_to_odom = np.array([
        [1 - 2 * (qy**2 + qz**2), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
        [2 * (qx * qy + qz * qw), 1 - 2 * (qx**2 + qz**2), 2 * (qy * qz - qx * qw)],
        [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx**2 + qy**2)],
    ])
    return (
        ned_to_enu(*position),
        (qx, qy, qz, qw),
        body_to_odom.T @ ned_to_enu(*velocity),
        (angular_velocity[0], -angular_velocity[1], -angular_velocity[2]),
        body_to_odom,
    )


def covariance(
    linear_variance, angular_variance, *, linear_rotation=None, angular_rotation=None
):
    """Pack two independent 3-axis covariance blocks into a ROS matrix."""
    matrix = np.zeros((6, 6))
    for offset, variances, basis in (
        (0, linear_variance, linear_rotation),
        (3, angular_variance, angular_rotation),
    ):
        diagonal = np.diag([
            value if math.isfinite(value) and value >= 0 else 1e6
            for value in variances
        ])
        block = basis @ diagonal @ basis.T if basis is not None else diagonal
        matrix[offset:offset + 3, offset:offset + 3] = block
    return matrix.ravel().tolist()
