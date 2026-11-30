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
colcon build
source install/setup.bash
```

Manual launch:

```bash
ros2 launch autonomy_support autonomy_system.launch.py
```

Pass `localization:=true` to enable the bridge's odometry and TF publishers
and use odometry for visualization.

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

This starts the autonomy nodes and the `rviz` container from
[docker-compose.dev.yaml](../docker/docker-compose.dev.yaml). Both services
use `uav-dev:latest`. RViz uses the graphical host's X11 display and mounts
the [localization view](../config/rviz/localization.rviz) and the
[Fast DDS UDP configuration](../config/rviz/fastdds-udp.xml) read-only. The
UDP configuration lets RViz receive ROS messages across the containers'
separate shared-memory namespaces.

Follow logs:

```bash
make dev_logs
```

## Automated Tests

Run the complete system verification gate with:

```bash
make test_system
```

The command builds `uav-dev:latest`, runs unit and ROS launch tests through
`colcon test`, then starts an isolated headless PX4 SITL stack for destructive
failure scenarios. It verifies the mission workflow, pause/resume, abort,
geofence return-home, low and critical battery recovery, stale-setpoint
landing, node termination, Micro XRCE-DDS loss, direct safety landing, QoS,
and publication rates.

The unit tests cover localization frame conventions, covariance rotation, and
conversion of PX4 attitude samples into ROS quaternions. Use the
[Week 5 localization check](04-running-simulation.md#week-5-localization-check)
for the live odometry, TF, and RViz checks.

GitHub Actions runs the same command on pushes and pull requests and attaches
the SITL log on failure when the runner produced one.

The SITL runner uses Compose project `uav_system_test` and ROS domain 73 by
default. Override the domain when necessary:

```bash
SYSTEM_TEST_ROS_DOMAIN_ID=74 make test_system
```

Failure logs are written to `log/test-results/system-sitl.log`. The test runner
always tears down its Compose stack.

## Adding ROS2 Nodes

Prefer adding new nodes as separate packages or clearly separated modules when
they own different responsibilities. Runtime packages should communicate
through `autonomy_interfaces` unless they intentionally wrap an external
interface. Only `flight_controller_bridge` should import `px4_msgs` or depend
on `/fmu/...` topic details.

ROS integration test utilities belong in `autonomy_integration_tests`, not in
runtime packages. Use fake PX4 tests for deterministic ROS contracts and the
headless SITL runner for behavior that depends on PX4 or transport failure.
