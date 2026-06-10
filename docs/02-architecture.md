# Architecture

The Week 3 architecture separates mission policy, PX4 integration, safety,
telemetry, and visualization behind project-owned ROS interfaces.

## Runtime Components

```mermaid
flowchart LR
    QGC[QGroundControl] <-- MAVLink --> PX4[PX4 SITL]
    PX4 <-- uXRCE-DDS --> Agent[Micro XRCE-DDS Agent]
    Agent <-- px4_msgs --> Bridge[flight_controller_bridge]
    Bridge <-- autonomy_interfaces --> Mission[mission_manager]
    Bridge --> Safety[safety_manager]
    Mission --> Safety
    Bridge --> Telemetry[telemetry_node]
    Mission --> Telemetry
    Safety --> Telemetry
    Bridge --> Visualization[visualization_node]
    Mission --> Visualization
    PX4 --> Gazebo[Gazebo Simulation]
```

## Package Boundaries

| Package | Responsibility |
|---|---|
| `autonomy_interfaces` | Project-owned messages and services |
| `flight_controller_bridge` | PX4 topics, QoS, commands, normalized state, and offboard streaming |
| `mission_manager` | Mission lifecycle, takeoff origin, waypoint progression, and operator API |
| `autonomy_support` | Safety evaluation, diagnostics, visualization, and system launch |
| `px4_msgs` | Checked-in PX4 message definitions used only by the bridge |

Only `flight_controller_bridge` imports `px4_msgs` or uses `/fmu/...` topics.
All project-owned topic and service names are relative and can be placed under
a launch namespace.

## Primary ROS Graph

| Interface | Producer/server | Consumer/client |
|---|---|---|
| `vehicle/state` | Bridge | Mission, safety, telemetry, visualization |
| `vehicle/position_setpoint` | Mission | Bridge, visualization |
| `mission/status` | Mission | Safety, telemetry |
| `mission/events` | Mission | Operator and logging tools |
| `safety/status` | Safety | Mission, telemetry |
| `safety/directive` | Safety | Bridge |
| `vehicle/{arm,disarm,land}` | Bridge | Mission |
| `vehicle/set_control_mode` | Bridge | Mission |
| `mission/{start,pause,resume,abort}` | Mission | Operator or API |

## Launch

The complete graph starts with:

```bash
ros2 launch autonomy_support autonomy_system.launch.py
```

Use `namespace:=uav1` to namespace project-owned interfaces. PX4 topics are
configured as bridge parameters in `autonomy_support/config/system.yaml`.
