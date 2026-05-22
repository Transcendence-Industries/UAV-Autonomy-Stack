# UAV-Autonomy-Stack

## Setup

- Install QGroundControl
- Build and open dev container

## Execution

- **On host machine**
    - Run QGroundControl
- **Inside dev container**
    - `cd /opt/PX4-Autopilot && make px4_sitl gz_x500`
    - `MicroXRCEAgent udp4 -p 8888`

## Troubleshooting

- On the host machine, execute `xhost +local:docker`
- Uncomment `"--gpus=all",` inside the `devcontainer.json`
- (Uncomment `"-e", "QT_X11_NO_MITSHM=1",` inside the `devcontainer.json`)

## Sources

- **Dev Setup**
    - https://docs.px4.io/main/en/dev_setup/dev_env_linux_ubuntu
    - https://docs.px4.io/main/en/ros2/user_guide
    - https://docs.qgroundcontrol.com/master/en/qgc-user-guide/getting_started/download_and_install.html
- **Simulation Config**
    - https://docs.px4.io/main/en/sim_gazebo_gz
