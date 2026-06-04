# Running Simulation

This runbook covers the normal local simulation workflow.

## Start QGroundControl

On the host machine:

```bash
xhost +local:docker
scripts/start_qgc.sh
```

## Start The Full Stack

Start PX4 SITL, Micro XRCE-DDS Agent, and the ROS2 mission manager:

```bash
make stack_up
```

Stop the full stack:

```bash
make stack_down
```

Reboot the full stack:

```bash
make stack_reboot
```

## Start Components Separately

Simulation stack only:

```bash
make sim_up
make sim_down
```

Mission manager development stack only:

```bash
make dev_up
make dev_down
make dev_logs
```

## Mission Control Services

The mission manager starts as a long-running ROS2 node and waits for an explicit
start command. After starting the simulation and development stacks, open a
shell in the running mission manager container:

```bash
docker exec -it uav_mission_manager bash
```

Source the ROS environment inside the container:

```bash
source /opt/ros/humble/setup.bash
source /opt/uav_ws/install/setup.bash
```

Inspect telemetry and wait until `mission_state` is `READY`:

```bash
ros2 topic echo /mission_manager/telemetry
```

Call the mission services:

```bash
ros2 service call /mission_manager/start std_srvs/srv/Trigger "{}"
ros2 service call /mission_manager/pause std_srvs/srv/Trigger "{}"
ros2 service call /mission_manager/resume std_srvs/srv/Trigger "{}"
ros2 service call /mission_manager/abort std_srvs/srv/Trigger "{}"
```

## Expected Behavior

After `/mission_manager/start`, the vehicle should arm, climb to the configured
takeoff altitude, fly the configured local NED waypoints, land, and disarm.

## Documentation TODO

Add screenshots or terminal examples for a known-good run after the workflow is
stable enough to use as a regression reference.
