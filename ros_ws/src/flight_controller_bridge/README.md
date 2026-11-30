# flight_controller_bridge

ROS2 package that owns the PX4 boundary for the autonomy stack.

## Responsibilities

- Subscribe to PX4 `/fmu/out/...` telemetry through `px4_msgs`
- Publish normalized `vehicle/state`
- Publish PX4-derived `localization/odom` and dynamic and static TF when
  `localization` is enabled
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
[the system configuration](../autonomy_support/config/system.yaml).
Project-owned topics and services are relative so a launch namespace can be
applied. Localization uses a namespaced frame tree when the launch has a
namespace. See [Coordinate Frames](../../../docs/02-architecture.md#coordinate-frames)
for frame ownership and timestamp behavior.

Full behavior is documented in
[../../../docs/06-px4-integration.md](../../../docs/06-px4-integration.md).
