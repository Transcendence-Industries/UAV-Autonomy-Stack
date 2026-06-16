# flight_controller_bridge

ROS2 package that owns the PX4 boundary for the autonomy stack.

## Responsibilities

- Subscribe to PX4 `/fmu/out/...` telemetry through `px4_msgs`
- Publish normalized `vehicle/state`
- Consume mission-owned `vehicle/position_setpoint`
- Provide `vehicle/arm`, `vehicle/disarm`, `vehicle/land`, and
  `vehicle/set_control_mode`
- Stream offboard heartbeats and trajectory setpoints to PX4
- Enforce stale-setpoint hold-then-land behavior
- Directly honor critical `LAND` safety directives

No other project runtime package should import `px4_msgs` or depend on PX4
topic names.

## Interfaces

PX4 topics are configured in
`ros_ws/src/autonomy_support/config/system.yaml`. Project-owned topics and
services are relative so a launch namespace can be applied.

Full behavior is documented in
[../../../docs/06-px4-integration.md](../../../docs/06-px4-integration.md).
