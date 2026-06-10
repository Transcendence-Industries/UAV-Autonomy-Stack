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

The mission-manager development container is built from `docker/Dockerfile.dev`.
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

## Adding ROS2 Nodes

Prefer adding new nodes as separate packages or clearly separated modules when
they own different responsibilities. Expected future packages include safety,
telemetry, visualization, mapping, planning, and exploration.

## Documentation TODO

Add linting, formatting, test, CI, branching, and contribution conventions once
those tools are introduced.
