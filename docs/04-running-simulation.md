# Running Simulation

This runbook covers the normal local simulation workflow.

## Start QGroundControl

On the host machine:

```bash
xhost +local:docker
scripts/start_qgc.sh
```

## Start The Full Stack

Start PX4 SITL, Micro XRCE-DDS Agent, and the ROS2 autonomy stack:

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

Autonomy development stack only:

```bash
make dev_up
make dev_down
make dev_logs
```

## Mission Control Services

The autonomy system starts as long-running ROS2 nodes and waits for an explicit
mission start command. After starting the simulation and development stacks,
open a shell in the running autonomy container:

```bash
docker exec -it uav_autonomy_stack bash
```

Source the ROS environment inside the container:

```bash
source /opt/ros/humble/setup.bash
source /opt/uav_ws/install/setup.bash
```

Inspect the ROS graph:

```bash
ros2 node list
ros2 topic list
ros2 service list
```

Wait until the mission is ready and safety is nominal:

```bash
ros2 topic echo /mission/status
ros2 topic echo /safety/status
```

Call the mission services:

```bash
ros2 service call /mission/start autonomy_interfaces/srv/MissionCommand "{reason: operator_start}"
ros2 service call /mission/pause autonomy_interfaces/srv/MissionCommand "{reason: operator_pause}"
ros2 service call /mission/resume autonomy_interfaces/srv/MissionCommand "{reason: operator_resume}"
ros2 service call /mission/abort autonomy_interfaces/srv/MissionCommand "{reason: operator_abort}"
```

To run under a vehicle namespace, start the launch file with
`namespace:=uav1`. Project-owned names move under that namespace, for example
`/uav1/mission/status` and `/uav1/vehicle/state`.

## Expected Behavior

After `mission/start`, the vehicle should arm, climb to the configured
takeoff altitude, fly the configured local NED waypoints, land, and disarm.

The bridge publishes `vehicle/state`, the mission manager publishes
`mission/status` and `mission/events`, the safety manager publishes
`safety/status` and `safety/directive`, telemetry publishes
`telemetry/diagnostics`, and visualization publishes `visualization/path` and
`visualization/markers`.

## Documentation TODO

Add screenshots or terminal examples for a known-good run after the workflow is
stable enough to use as a regression reference.
