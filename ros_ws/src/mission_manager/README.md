# mission_manager

ROS2 package responsible for the current autonomous waypoint mission behavior.

The package contains:

- `mission_manager_node.py`: mission state machine, ROS services, telemetry
- `px4_interface.py`: PX4 topic interface and offboard-control helpers
- `configs/mission.yaml`: default waypoint mission configuration
- `launch/mission_manager.launch.py`: launch entry point

## Run

From a sourced ROS2 workspace:

```bash
ros2 launch mission_manager mission_manager.launch.py
```

## Interfaces

Services:

- `/mission_manager/start`
- `/mission_manager/pause`
- `/mission_manager/resume`
- `/mission_manager/abort`

Telemetry:

- `/mission_manager/telemetry`

Full package behavior is documented in
[../../../docs/05-mission-manager.md](../../../docs/05-mission-manager.md).
