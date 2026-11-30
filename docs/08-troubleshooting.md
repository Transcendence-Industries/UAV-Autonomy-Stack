# Troubleshooting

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

## RViz Window or Empty View

If the RViz window does not open, check the container from the graphical host.
Confirm X11 access and that `DISPLAY` is set in the shell that launched Compose.

```bash
docker logs --tail 100 rviz
```

The bundled RViz view uses `odom`. A `tf2_echo` message about a missing frame
can appear before the listener receives its first transform. If the warning
persists after `mission/status` reaches `READY`, run these commands inside
the autonomy container with the ROS environment sourced.

```bash
ros2 param get /flight_controller_bridge localization
ros2 topic echo --once /localization/odom
ros2 run tf2_ros tf2_echo odom base_link
```

If localization is disabled, use `LOCALIZATION=true make stack_reboot` for the
odometry view. For standard mode, the path and marker topics use `local_enu`.

If the autonomy container receives odometry and RViz still receives no data,
check that the RViz container uses the mounted UDP configuration.

```bash
docker exec rviz printenv FASTRTPS_DEFAULT_PROFILES_FILE
```

The expected value is `/opt/uav_ws/rviz-fastdds.xml`. To apply an RViz Compose
change to a running full stack, recreate just the viewer from the repository
root.

```bash
docker compose -p uav_stack \
  -f docker/docker-compose.sim.yaml -f docker/docker-compose.dev.yaml \
  up --detach --no-deps --no-build --pull never rviz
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
