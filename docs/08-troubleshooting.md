# Troubleshooting

This document is a placeholder for known failure modes and recovery steps.

## Initial Checks

- Confirm Docker is running.
- Confirm the base image exists or run `make base_image`.
- Confirm QGroundControl is running on the host if you need ground-control UI.
- Confirm X11 access was granted with `xhost +local:docker`.
- Confirm the mission manager sees telemetry:

```bash
docker exec -it uav_mission_manager bash
source /opt/ros/humble/setup.bash
source /opt/uav_ws/install/setup.bash
ros2 topic echo /mission_manager/telemetry
```

## Common Areas To Document

- Gazebo window or rendering issues
- QGroundControl connection issues
- PX4 preflight checks not passing
- Mission manager stuck in `WAITING_FOR_PX4`
- Mission manager stuck in `READY`
- Offboard mode rejected by PX4
- Docker network or host-mode conflicts
- ROS2 topic visibility problems

## Documentation TODO

Replace this placeholder with concrete symptoms, likely causes, diagnostic
commands, and fixes as issues are encountered.
