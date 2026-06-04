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
- `mission_manager`: ROS2 node that commands offboard position setpoints
- `QGroundControl`: ground control UI for vehicle monitoring and manual checks

## Current Mission Flow

1. Start PX4 SITL and Gazebo.
2. Start Micro XRCE-DDS Agent.
3. Start the ROS2 mission manager.
4. Wait for PX4 telemetry and local position validity.
5. Call `/mission_manager/start`.
6. Mission manager arms, takes off, flies configured waypoints, lands, and
   disarms.

## Project Direction

The intended direction is documented in [ROADMAP.md](../ROADMAP.md). In short,
the project should evolve toward modular UAV autonomy with safety-constrained
mission planning, mapping, exploration, and eventually multi-agent extension.

This overview should remain factual and current. Future goals belong in the
roadmap unless they are already implemented.
