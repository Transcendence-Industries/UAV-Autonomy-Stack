# UAV-Autonomy-Stack

Simulation-first autonomous UAV stack built around PX4, ROS2 Humble, Docker,
Gazebo, Micro XRCE-DDS, RViz, and QGroundControl.

The current system provides a reproducible PX4 SITL environment and a ROS2
mission manager capable of running a configurable waypoint mission through PX4
offboard position control.

## Current Capabilities

- PX4 SITL using the Gazebo X500 model
- Micro XRCE-DDS bridge between PX4 and ROS2
- Dockerized simulation and mission-manager development stacks
- ROS2 mission manager with explicit start, pause, resume, and abort services
- Configurable waypoint mission using local NED coordinates
- Basic telemetry publication and failsafe landing behavior
- PX4-derived ROS odometry and TF in localization mode, with an RViz view for
  the estimated trajectory, commanded path, and vehicle heading

## Quickstart

Initialize submodules and download QGroundControl:

```bash
git submodule update --init --recursive
scripts/download.qgc.sh
```

Allow Docker containers to use the host X server, then start QGroundControl:

```bash
xhost +local:docker
scripts/start_qgc.sh
```

Start the full simulation stack, including RViz:

```bash
make stack_up
```

For the localization demo, start with `LOCALIZATION=true make stack_up`. If
the stack is already running, use `LOCALIZATION=true make stack_reboot`.

Run the complete automated unit, ROS integration, and headless SITL suite:

```bash
make test_system
```

For detailed operating steps, including telemetry checks and mission service
calls, see [Running Simulation](docs/04-running-simulation.md).

## Documentation

- [Overview](docs/01-overview.md)
- [Architecture](docs/02-architecture.md)
- [Setup](docs/03-setup.md)
- [Running Simulation](docs/04-running-simulation.md)
- [Mission Manager](docs/05-mission-manager.md)
- [PX4 Integration](docs/06-px4-integration.md)
- [Development](docs/07-development.md)
- [Troubleshooting](docs/08-troubleshooting.md)
- [Safety](docs/09-safety.md)

The long-term project direction is tracked in [ROADMAP.md](ROADMAP.md).

## Repository Layout

```text
docker/      Docker images and compose files for PX4 SITL and ROS2 nodes
docs/        Project documentation, runbooks, architecture notes, and diagrams
ros_ws/      ROS2 workspace containing project packages and PX4 message types
scripts/     Host helper scripts for QGroundControl
```
