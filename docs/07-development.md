# Development

This document describes local development workflows and repository conventions.

## ROS Workspace

The ROS2 workspace lives in:

```text
ros_ws/
```

Manual build:

```bash
cd ros_ws
colcon build --packages-select px4_msgs
colcon build --packages-select mission_manager
source install/setup.bash
```

Manual launch:

```bash
ros2 launch mission_manager mission_manager.launch.py
```

## Docker Development Image

The autonomy-stack development container is built from `docker/Dockerfile.dev`.
It copies `ros_ws/src` into `/opt/uav_ws/src`, installs dependencies through
`rosdep`, and builds with `colcon`. The `px4_msgs` package is built in a
separate Docker layer before the rest of the workspace. Docker therefore
reuses its generated interfaces unless `px4_msgs` itself or the base image
changes.

Start the development stack:

```bash
make dev_up
```

Follow logs:

```bash
make dev_logs
```

## Automated Tests

Run the complete Week 3 verification gate with:

```bash
make test_week3
```

The command builds `uav-dev:latest`, runs unit and ROS launch tests through
`colcon test`, then starts an isolated headless PX4 SITL stack for destructive
failure scenarios. It verifies the mission workflow, pause/resume, abort,
stale-setpoint landing, node termination, Micro XRCE-DDS loss, direct safety
landing, QoS, and publication rates.

The SITL runner uses Compose project `uav_week3_test` and ROS domain 73 by
default. Override the domain when necessary:

```bash
WEEK3_TEST_ROS_DOMAIN_ID=74 make test_week3
```

Failure logs are written to `test-results/week3-sitl.log`. The test runner
always tears down its Compose stack.

## Adding ROS2 Nodes

Prefer adding new nodes as separate packages or clearly separated modules when
they own different responsibilities. Expected future packages include safety,
telemetry, visualization, mapping, planning, and exploration.

ROS integration test utilities belong in `autonomy_integration_tests`, not in
runtime packages. Use fake PX4 tests for deterministic ROS contracts and the
headless SITL runner for behavior that depends on PX4 or transport failure.
