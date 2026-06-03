# UAV-Autonomy-Stack

## Setup

- `git submodule update --init --recursive`
- Download QGroundControl: `scripts/download.qgc.sh`
- Build and open dev container

## Execution

- **On host machine**
    - `xhost +local:docker`
    - Run QGroundControl: `scripts/start_qgc.sh`
- **Simulation stack**
    - `make sim_up`
    - `make sim_down`
- **Mission Manager dev stack**
    - `make dev_up`
    - `make dev_down`
    - `make dev_logs`
- **Full stack**
    - `make stack_up`
    - `make stack_down`

The Docker setup uses `docker/Dockerfile.base` as the shared PX4/ROS/MicroXRCEAgent base image for the dev container and simulation stack. `docker/Dockerfile.dev` extends that base image, copies `ros_ws/src`, and builds the mission manager development image.

## Sources

- **Dev Setup**
    - https://docs.px4.io/main/en/dev_setup/dev_env_linux_ubuntu
    - https://docs.px4.io/main/en/ros2/user_guide
    - https://docs.qgroundcontrol.com/master/en/qgc-user-guide/getting_started/download_and_install.html
- **Simulation Config**
    - https://docs.px4.io/main/en/sim_gazebo_gz
