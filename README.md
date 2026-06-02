# UAV-Autonomy-Stack

## Setup

- `git submodule update --init --recursive`
- Install QGroundControl
- Build and open dev container

## Execution

- **On host machine**
    - `xhost +local:docker`
    - Run QGroundControl
- **Inside dev container**
    - `cd /opt/PX4-Autopilot`
    - `make px4_sitl gz_x500`
    - `MicroXRCEAgent udp4 -p 8888`

## Sources

- **Dev Setup**
    - https://docs.px4.io/main/en/dev_setup/dev_env_linux_ubuntu
    - https://docs.px4.io/main/en/ros2/user_guide
    - https://docs.qgroundcontrol.com/master/en/qgc-user-guide/getting_started/download_and_install.html
- **Simulation Config**
    - https://docs.px4.io/main/en/sim_gazebo_gz
