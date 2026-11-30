# autonomy_support

ROS2 package containing support nodes and the full-system launch file.

## Nodes

- `safety_manager`: evaluates vehicle freshness, PX4 failsafe state, local
  position validity, and safety severity
- `telemetry_node`: publishes `telemetry/diagnostics` for operator and
  dashboard tooling
- `visualization_node`: publishes path and marker data for RViz/Foxglove,
  converting NED setpoints to ENU for display. It uses vehicle state in
  `local_enu` in standard mode and odometry pose and heading in `odom` when
  localization is enabled

## Launch

Normal operation starts the full graph:

```bash
ros2 launch autonomy_support autonomy_system.launch.py
```

Optional arguments:

- `namespace`: vehicle namespace for project-owned ROS names and localization frames
- `localization`: enables PX4-derived odometry, TF, and odometry-backed
  visualization. Defaults to `false`
- `system_config`: system parameter file
- `mission_config`: mission waypoint file

Default system parameters live in `config/system.yaml`.

Operating steps are documented in
[../../../docs/04-running-simulation.md](../../../docs/04-running-simulation.md).
