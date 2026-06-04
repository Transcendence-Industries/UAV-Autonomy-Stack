# Architecture

This document describes the runtime architecture and ownership boundaries of
the UAV autonomy stack.

## Runtime Components

```mermaid
flowchart LR
    QGC[QGroundControl] <-- MAVLink --> PX4[PX4 SITL]
    PX4 <-- uXRCE-DDS --> Agent[Micro XRCE-DDS Agent]
    Agent <-- DDS/ROS2 --> Mission[mission_manager]
    PX4 --> Gazebo[Gazebo Simulation]
```

## Container Layout

- `docker/docker-compose.sim.yaml`
  - `px4_sitl`: runs PX4 SITL and Gazebo
  - `microdds_agent`: runs `MicroXRCEAgent udp4 -p 8888`
- `docker/docker-compose.dev.yaml`
  - `mission_manager`: builds and runs the ROS2 workspace

The shared base image is built from `docker/Dockerfile.base`. The development
image is built from `docker/Dockerfile.dev`.

## ROS2 Package Boundaries

- `mission_manager`
  - High-level mission state machine
  - Mission command services
  - Basic telemetry publication
  - PX4 offboard-control intent
- `px4_msgs`
  - PX4 message definitions used by the ROS2 bridge
  - Vendor-style dependency copied from PX4 message definitions

## Mission Manager State Machine

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> WAITING_FOR_PX4
    WAITING_FOR_PX4 --> READY: telemetry ready
    READY --> ARMING: start
    ARMING --> TAKEOFF: armed
    TAKEOFF --> WAYPOINT_MISSION: altitude reached
    WAYPOINT_MISSION --> LANDING: waypoints complete
    WAYPOINT_MISSION --> PAUSED: pause
    PAUSED --> WAYPOINT_MISSION: resume
    LANDING --> DISARMING: landed
    DISARMING --> COMPLETE: disarmed
    ARMING --> FAILSAFE: timeout/failsafe
    TAKEOFF --> FAILSAFE: timeout/failsafe
    WAYPOINT_MISSION --> FAILSAFE: abort/timeout/failsafe
    LANDING --> FAILSAFE: timeout/failsafe
```

## Documentation TODO

As more nodes are added, this file should become the main map of system
responsibilities, ROS graph interfaces, and data/control flow.
