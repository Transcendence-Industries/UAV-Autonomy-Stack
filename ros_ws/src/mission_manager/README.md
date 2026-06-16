# mission_manager

ROS2 package responsible for autonomous waypoint mission behavior and mission
lifecycle state.

The package contains:

- `mission_manager_node.py`: mission state machine, typed ROS services,
  mission status, mission events, and setpoint publication
- `mission_policy.py`: pure mission transition and waypoint policy helpers
- `configs/mission.yaml`: default waypoint mission configuration

## Run

From a sourced ROS2 workspace:

```bash
ros2 launch autonomy_support autonomy_system.launch.py
```

The package can still be launched by its package-local launch file for focused
development, but normal operation starts the full autonomy graph through
`autonomy_support`.

## Interfaces

Services:

- `mission/start`
- `mission/pause`
- `mission/resume`
- `mission/abort`

Publications:

- `mission/status`
- `mission/events`
- `vehicle/position_setpoint`

Subscriptions and clients:

- `vehicle/state`
- `safety/status`
- `safety/directive`
- `vehicle/arm`
- `vehicle/disarm`
- `vehicle/land`
- `vehicle/set_control_mode`

All mission services use `autonomy_interfaces/srv/MissionCommand`.
All project-owned names are relative so launch files can apply a vehicle
namespace.

Full package behavior is documented in
[../../../docs/05-mission-manager.md](../../../docs/05-mission-manager.md).
