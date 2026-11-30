# Running Simulation

This runbook covers the normal local simulation workflow.

## Start QGroundControl

On the host machine:

```bash
xhost +local:docker
scripts/start_qgc.sh
```

## Start The Full Stack

Start PX4 SITL, Gazebo, Micro XRCE-DDS Agent, the ROS2 autonomy stack, and RViz:

```bash
make stack_up
```

RViz loads the localization view with `odom` as its fixed frame. For the
standard mission view, set the fixed frame to `local_enu` and use the Commanded
Path and Vehicle Heading displays. For odometry and TF, start the stack in
[localization mode](#week-5-localization-check).

Stop the full stack:

```bash
make stack_down
```

Reboot the full stack:

```bash
make stack_reboot
```

## Start Components Separately

Simulation stack with PX4 SITL, Gazebo, and Micro XRCE-DDS Agent:

```bash
make sim_up
make sim_down
```

Autonomy development stack with RViz:

```bash
make dev_up
make dev_down
make dev_logs
```

Use either the combined stack or the separate stacks. The development stack
and combined stack use the same container names for autonomy and RViz.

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

## Week 5 Localization Check

Run the Month 1 regression suite, then start the X500 stack with localization
enabled. Stop any running demo stack before starting the regression suite.

```bash
make test_system
LOCALIZATION=true make stack_up
```

If the full stack is already running, use
`LOCALIZATION=true make stack_reboot` to enable odometry and TF. To return to
the standard mission mode, use `LOCALIZATION=false make stack_reboot`.

With the ROS environment sourced in the autonomy container, wait for the mission
to report `READY`. Check the odometry stream and both TF edges in separate
terminals.

```bash
ros2 topic echo --once /localization/odom
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link imu_link
```

Once a valid odometry sample arrives, RViz shows TF, the vehicle heading, and
the estimated position in `odom`. The commanded path appears as the mission
publishes setpoints. `make stack_down` closes Gazebo and RViz.

Start a bag recording, then run the default waypoint mission from another
terminal.

```bash
ros2 bag record -o /tmp/week5-localization /localization/odom /tf /tf_static /mission/status
ros2 service call /mission/start autonomy_interfaces/srv/MissionCommand "{reason: week5_localization}"
```

During takeoff, odometry Z should increase by about 5 m. From the first
waypoint to the second, odometry Y should increase by about 10 m. From the
second to the third, odometry X should increase by about 10 m. Check that the
RViz arrow agrees with the vehicle heading in QGroundControl. At a north
heading, the arrow points along positive odometry Y. The bag should show equal
timestamps for odometry and the corresponding `odom → base_link` transforms.
Confirm the mission lands and disarms.

After disarm, watch `ros2 topic hz /localization/odom` and briefly pause PX4 SITL
with `docker pause uav_px4_sitl`. Confirm that odometry stops and the RViz
vehicle marker expires, then run `docker unpause uav_px4_sitl` and confirm
publication resumes. Stop the bag recorder with Ctrl+C, then run
`docker cp uav_autonomy_stack:/tmp/week5-localization .` on the host before
stopping the stack.

## Failure Demonstrations

Run the full automated failure demonstration suite:

```bash
make test_system
```

For deterministic local launch demonstrations without full PX4 SITL, use the
integration launch tests in the development container. They cover operator
abort, geofence return-home, low-battery return-home, critical-battery land,
and direct safety land.

Manual battery injection is available in a running stack:

```bash
ros2 topic pub --once /simulation/battery_percentage std_msgs/msg/Float32 "{data: 0.25}"
ros2 topic pub --once /simulation/battery_percentage std_msgs/msg/Float32 "{data: 0.10}"
```

The first command should trigger return-home during an active waypoint mission.
The second should trigger failsafe land.
