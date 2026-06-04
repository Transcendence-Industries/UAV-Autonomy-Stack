# ROS Workspace

This workspace contains the ROS2 packages used by the UAV autonomy stack.

## Packages

### `mission_manager`

High-level mission state machine and PX4 offboard-control integration.

Package docs: [src/mission_manager/README.md](src/mission_manager/README.md)

### `px4_msgs`

PX4 ROS2 message and service definitions used by the Micro XRCE-DDS bridge.

This package is treated as an external interface dependency. Avoid editing it
unless synchronizing with a known PX4 message version.

## Manual Build

```bash
colcon build --packages-select px4_msgs
colcon build --packages-select mission_manager
source install/setup.bash
```

## Manual Execution

```bash
ros2 launch mission_manager mission_manager.launch.py
```

For full system operation, prefer the root-level Docker workflows documented in
[../docs/04-running-simulation.md](../docs/04-running-simulation.md).
