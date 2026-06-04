# PX4 Integration

This document records the assumptions and interfaces between ROS2 mission logic
and PX4.

## Communication Path

PX4 publishes and receives uORB data through uXRCE-DDS. The Micro XRCE-DDS
Agent exposes those interfaces to ROS2 using `px4_msgs`.

```text
PX4 SITL <-> Micro XRCE-DDS Agent <-> ROS2 nodes
```

## Current PX4 Topics Used By Mission Manager

Published by ROS2:

| Topic | Message | Purpose |
|---|---|---|
| `/fmu/in/vehicle_command` | `px4_msgs/msg/VehicleCommand` | Arm, disarm, land, set mode |
| `/fmu/in/offboard_control_mode` | `px4_msgs/msg/OffboardControlMode` | Keep PX4 in position offboard mode |
| `/fmu/in/trajectory_setpoint` | `px4_msgs/msg/TrajectorySetpoint` | Command local position setpoints |

Subscribed by ROS2:

| Topic | Message | Purpose |
|---|---|---|
| `/fmu/out/vehicle_status_v1` | `px4_msgs/msg/VehicleStatus` | Arming, nav state, failsafe, preflight |
| `/fmu/out/vehicle_local_position_v1` | `px4_msgs/msg/VehicleLocalPosition` | Local NED position and velocity |
| `/fmu/out/vehicle_land_detected` | `px4_msgs/msg/VehicleLandDetected` | Landed state |

## Coordinate Convention

The mission manager uses PX4 local NED coordinates:

- `x`: north/local forward axis
- `y`: east/local right axis
- `z`: down axis

Altitude above the local origin is negative `z`. For example, 5 meters above the
origin is represented as `z = -5.0`.

## Offboard Control Assumptions

The current implementation uses position-only offboard control. It sends
`OffboardControlMode` with `position = true` and publishes
`TrajectorySetpoint.position`.

## Documentation TODO

Add version compatibility notes for PX4, `px4_msgs`, topic names, and QoS
settings whenever those dependencies are pinned or upgraded.
