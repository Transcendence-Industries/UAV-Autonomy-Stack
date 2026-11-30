# Architecture

The mission architecture separates mission policy, PX4 integration, safety,
telemetry, and visualization behind project-owned ROS interfaces.

## Runtime Components

```mermaid
flowchart LR
    QGC[QGroundControl] <-- MAVLink --> PX4[PX4 SITL]
    PX4 <-- uXRCE-DDS --> Agent[Micro XRCE-DDS Agent]
    Agent <-- px4_msgs --> Bridge[flight_controller_bridge]
    Bridge <-- autonomy_interfaces --> Mission[mission_manager]
    Bridge -- vehicle/state --> Safety[safety_manager]
    Mission -- mission/status --> Safety
    Safety -- safety/status/directive --> Mission
    Safety -- safety/directive --> Bridge
    Bridge -- vehicle/state --> Telemetry[telemetry_node]
    Mission -- mission/status --> Telemetry
    Safety -- safety/status --> Telemetry
    Telemetry -- telemetry/diagnostics --> Ops[Operator tools]
    Bridge -- vehicle/state --> Visualization[visualization_node]
    Bridge -- localization/odom --> Visualization
    Bridge -- localization/odom and TF --> RViz[RViz]
    Mission -- vehicle/position_setpoint --> Visualization
    Visualization -- path/markers --> RViz
    PX4 --> Gazebo[Gazebo Simulation]
```

## Package Boundaries

| Package | Responsibility |
|---|---|
| `autonomy_interfaces` | Project-owned messages and services |
| `flight_controller_bridge` | PX4 topics, QoS, commands, normalized state, odometry and TF, and offboard streaming |
| `mission_manager` | Mission lifecycle, takeoff origin, waypoint progression, and operator API |
| `autonomy_support` | Safety evaluation, diagnostics, visualization, and system launch |
| `px4_msgs` | Checked-in PX4 message definitions used only by the bridge |

Only `flight_controller_bridge` imports `px4_msgs` or uses `/fmu/...` topics.
All project-owned topic and service names are relative and can be placed under
a launch namespace.

## Primary ROS Graph

| Interface | Producer/server | Consumer/client |
|---|---|---|
| `vehicle/state` | Bridge | Mission, safety, telemetry, visualization in standard mode |
| `localization/odom` | Bridge with localization enabled | Visualization, RViz |
| `/tf`, `/tf_static` | Bridge with localization enabled | RViz and TF consumers |
| `vehicle/position_setpoint` | Mission | Bridge, visualization |
| `mission/status` | Mission | Safety, telemetry |
| `mission/events` | Mission | Operator and logging tools |
| `safety/status` | Safety | Mission, telemetry |
| `safety/directive` | Safety | Mission, bridge |
| `telemetry/diagnostics` | Telemetry | Operator and dashboard tools |
| `visualization/path` | Visualization | RViz/Foxglove |
| `visualization/markers` | Visualization | RViz/Foxglove |
| `vehicle/{arm,disarm,land}` | Bridge | Mission |
| `vehicle/set_control_mode` | Bridge | Mission |
| `mission/{start,pause,resume,abort}` | Mission | Operator or API |

## Coordinate Frames

The bridge publishes vehicle state and accepts position setpoints in
`local_ned`, the PX4 local north-east-down frame. The mission home in
`mission/status` uses that same frame.

The default simulation uses `local_enu`, the east-north-up representation of the
PX4 local origin, for paths and markers. With `localization:=true`, use `odom` as
the RViz fixed frame.

```text
odom (local ENU)
└── base_link (body FLU)     dynamic, flight_controller_bridge
    └── imu_link             static, flight_controller_bridge
```

In the X500 baseline, the simulated IMU is aligned with `base_link`. With
`namespace:=uav1`, the bridge prefixes each frame with `uav1/`.
Future SLAM will publish `map → odom`, leaving the local odometry source in
charge of `odom → base_link`.

PX4 EKF2 propagates its state using the IMU and corrects it with aiding sensors
in the default X500 setup. The bridge converts EKF2's NED position and FRD
attitude into the `odom` pose and expresses twist in the FLU body frame. Odometry
and dynamic TF share the DDS-synchronized PX4 sample timestamp. Publication
stops when samples go stale or local position becomes invalid. RViz's position
marker follows the estimated pose, while `visualization/path` shows the
commanded setpoints. EKF2 resets can cause a step in the baseline pose.

## Launch

The complete graph starts with:

```bash
ros2 launch autonomy_support autonomy_system.launch.py
```

Use `namespace:=uav1` to namespace project-owned interfaces. PX4 topics are
configured as bridge parameters in `autonomy_support/config/system.yaml`.
Pass `localization:=true` to enable odometry and TF. The Docker workflow sets
this argument from `LOCALIZATION` and starts RViz as a separate viewer in
the [autonomy Compose file](../docker/docker-compose.dev.yaml).
