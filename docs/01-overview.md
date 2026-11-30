# Overview

This project is a simulation-first autonomous UAV stack. It combines PX4 SITL,
ROS2 Humble, Gazebo, Micro XRCE-DDS, Docker, and QGroundControl into a
reproducible development environment for building higher-level autonomy logic.

The current implementation focuses on a single simulated quadrotor running a
configured waypoint mission. PX4 owns the low-level flight stack and vehicle
dynamics, while ROS2 nodes provide mission-level behavior.

## Current System

- `px4_sitl`: PX4 SITL with the Gazebo X500 model
- `microdds_agent`: Micro XRCE-DDS Agent for PX4-to-ROS2 communication
- `flight_controller_bridge`: ROS2 boundary for PX4 topics, commands, and
  normalized vehicle state. Publishes EKF2 odometry and TF in localization mode
- `mission_manager`: ROS2 node that owns mission lifecycle and waypoint
  progression through project-owned interfaces
- `safety_manager`: ROS2 node that evaluates current vehicle and mission
  safety state
- `telemetry_node`: ROS2 diagnostics publisher for operator and dashboard
  tooling
- `visualization_node`: ROS2 path and marker publisher for RViz/Foxglove
- `rviz`: graphical viewer started by the autonomy Compose file
- `QGroundControl`: ground control UI for vehicle monitoring and manual checks

## Current Mission Flow

1. Start PX4 SITL and Gazebo.
2. Start Micro XRCE-DDS Agent.
3. Start the ROS2 autonomy system launch file.
4. Wait for fresh `vehicle/state`, nominal `safety/status`, and `READY`
   `mission/status`.
5. Call `mission/start`.
6. Mission manager requests offboard mode and arm through the bridge, then
   publishes setpoints for takeoff, waypoint flight, landing, and disarm.

## Project Direction

The intended direction is documented in [ROADMAP.md](../ROADMAP.md). In short,
the project should evolve toward modular UAV autonomy with safety-constrained
mission planning, mapping, exploration, and eventually multi-agent extension.

This overview should remain factual and current. Future goals belong in the
roadmap unless they are already implemented.
