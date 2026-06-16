# Troubleshooting

This document is a placeholder for known failure modes and recovery steps.

## Initial Checks

- Confirm Docker is running.
- Confirm the base image exists or run `make base_image`.
- Confirm QGroundControl is running on the host if you need ground-control UI.
- Confirm X11 access was granted with `xhost +local:docker`.
- Confirm the autonomy nodes are running and publishing state:

```bash
docker exec -it uav_autonomy_stack bash
source /opt/ros/humble/setup.bash
source /opt/uav_ws/install/setup.bash
ros2 node list
ros2 topic echo /vehicle/state
ros2 topic echo /mission/status
ros2 topic echo /safety/status
```

## Common Areas To Document

- Gazebo window or rendering issues
- QGroundControl connection issues
- PX4 preflight checks not passing
- Mission manager stuck in `WAITING_FOR_VEHICLE`
- Mission manager stuck in `READY`
- Offboard mode rejected by PX4
- Docker network or host-mode conflicts
- ROS2 topic visibility problems
- Safety status stale or critical during active flight
- Bridge stale-setpoint hold followed by land

## Documentation TODO

Replace this placeholder with concrete symptoms, likely causes, diagnostic
commands, and fixes as issues are encountered.
