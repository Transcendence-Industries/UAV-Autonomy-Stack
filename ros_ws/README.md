# ROS Workspace

This workspace contains the ROS2 packages used by the UAV autonomy stack.

## Packages

### `mission_manager`

High-level mission state machine, waypoint progression, and operator mission
services. It communicates only through `autonomy_interfaces`.

Package docs: [src/mission_manager/README.md](src/mission_manager/README.md)

### `flight_controller_bridge`

PX4-facing bridge for `/fmu/...` topics, PX4 QoS, vehicle commands, normalized
vehicle state, and offboard setpoint streaming.

Package docs: [src/flight_controller_bridge/README.md](src/flight_controller_bridge/README.md)

### `autonomy_support`

Safety, telemetry, visualization, and the full-system launch entry point.

Package docs: [src/autonomy_support/README.md](src/autonomy_support/README.md)

### `autonomy_interfaces`

Project-owned ROS2 messages and services used between runtime packages.

Package docs: [src/autonomy_interfaces/README.md](src/autonomy_interfaces/README.md)

### `px4_msgs`

PX4 ROS2 message and service definitions used by the Micro XRCE-DDS bridge.

This package is treated as an external interface dependency. Avoid editing it
unless synchronizing with a known PX4 message version.

## Manual Build

```bash
colcon build
source install/setup.bash
```

## Manual Execution

```bash
ros2 launch autonomy_support autonomy_system.launch.py
```

For full system operation, prefer the root-level Docker workflows documented in
[../docs/04-running-simulation.md](../docs/04-running-simulation.md).
