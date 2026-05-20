## Initial Ideas

### Introduction
- Simulation to Hardware
- Drone maps its environment
- Drone intercepts targets
- Drone coordinates in swarms

### Phase 1: UAV Autonomy Stack Simulation
**Tech Stack**
- ROS2
- PX4 or ArduPilot
- Gazebo or Isaac Sim
- MAVLink
- Dockerized dev environment
- CI tests for mission logic

**Deliverables**
- Drone can take off, follow waypoints, avoid geofences, land safely
- Mission planner node
- Telemetry dashboard
- Clean architecture diagram

### Phase 2: Mapping & Navigation
**Features**
- visual-inertial odometry or simulated GPS-denied navigation
- 2D/3D occupancy grid
- SLAM with RTAB-Map, ORB-SLAM3, or Cartographer
- frontier-based exploration
- path planning with A*, RRT*, or MPC

**Demo**
> Drone autonomously explores an unknown indoor/outdoor environment, builds a map, and returns home.

### Phase 3: Target Detection & Tracking
**Features**
- detect moving objects in simulation
- track object using Kalman filter / SORT / DeepSORT
- estimate relative position
- follow or observe from a safe standoff distance
- abort if safety constraints are violated

**Demo**
> Drone detects a moving vehicle/person marker, tracks it, predicts its motion, and maintains safe observation distance.

### Phase 4: Multi-Agent Coordination
**Features**
- task allocation
- formation flight
- area coverage
- communication loss handling
- collision avoidance
- shared map merging

**Demo**
> Three UAVs cooperatively explore an area, divide frontiers, avoid duplicate coverage, and share discovered map regions.

### Conclusion
**Project Architecture**
```
uav_autonomy_stack/
  ros2_ws/
    perception/
    mapping/
    planning/
    control/
    mission_manager/
    multi_agent/
    sim_bridge/
  docker/
  docs/
  tests/
  dashboards/
  videos/
```

**Make it Outstanding**
- simulation-to-real transfer notes
- hardware-in-the-loop or software-in-the-loop tests
- failure cases and safety constraints
- latency/FPS/CPU/GPU metrics
- Docker setup
- ROS2 launch files
- recorded demos
- architecture diagrams
- benchmark table
- short technical blog posts per module

> Built a ROS2/PX4 autonomous UAV system with simulation-to-real deployment, SLAM-based exploration, dynamic object tracking, mission planning, MAVLink integration, and multi-agent coordination; implemented core planning/control modules in C++ and Python with Dockerized simulation, telemetry dashboards, and safety-constrained test scenarios.

---

## Software

|                     |                                  |
| ------------------- | -------------------------------- |
| OS                  | Ubuntu 24.04 LTS                 |
| Robotics middleware | ROS2 Jazzy                       |
| Flight stack        | PX4 Autopilot                    |
| Simulator           | Gazebo Harmonic                  |
| PX4-ROS bridge      | uXRCE-DDS / Micro XRCE-DDS Agent |
| Ground Control      | QGroundControl                   |

**Dockerized Dev Setup**
- [Ubuntu Development Environment](https://docs.px4.io/main/en/dev_setup/dev_env_linux_ubuntu)

**Flight Model**
- Start with a generic PX4 quadrotor
- Later switch to a Holybro S500 / X500

---

## Hardware
**Holybro S500 / X500 Dev Kit**
- Frame
- Motors
- ESCs (Electronic Speed Controllers)
- Propellers
- PDB (Power Distribution Board)
- Pixhawk 6C / 6X (Flight Controller)
- GPS module
- Telemetry radio (433 MHz)

**Accessoires**
- Battery
	- 4S LiPo
	- 3000-5000 mAh
	- >= 20C discharge
	- XT60 connector
- Battery charger
	- ???
- RC system (receiver)
	- Radiomaster RP1
	- Radiomaster R81
	- Radiomaster ER4
- Remote controller (transmitter)
	- Radiomaster TX16S
- Companion computer
	- Raspberry Pi
	- Nvidia Jetson
- Additional sensors
	- ...
