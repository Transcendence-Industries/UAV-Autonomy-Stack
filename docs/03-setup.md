# Setup

This document covers environment setup for running the UAV autonomy stack.

## Host Assumptions

- Linux host with Docker and Docker Compose
- X11 display available for Gazebo, RViz, and QGroundControl
- Repository cloned with submodules initialized

## Initial Setup

```bash
git submodule update --init --recursive
scripts/download.qgc.sh
```

Allow Docker containers to connect to the host X server:

```bash
xhost +local:docker
```

## Docker Images

The base image contains PX4, ROS2 Humble Desktop (including RViz), Micro
XRCE-DDS Agent, and common build tools:

```bash
make base_image
```

To force a rebuild:

```bash
make base_rebuild
```

The autonomy and RViz containers use the same `uav-dev:latest` image. The
simulation and development Compose files are combined by `make stack_up`.

## QGroundControl

Start QGroundControl from the host:

```bash
scripts/start_qgc.sh
```

QGroundControl is used for observing the simulated vehicle and validating the
PX4 side of the stack.

## Documentation TODO

Add exact host package prerequisites, GPU/display notes, and known setup
differences for non-Ubuntu hosts when those workflows are tested.
