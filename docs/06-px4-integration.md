# PX4 Integration

`flight_controller_bridge` is the only project package that communicates with
PX4 through `px4_msgs`.

## PX4 Topics

| Topic | Direction | Purpose |
|---|---|---|
| `/fmu/in/vehicle_command` | Bridge to PX4 | Arm, disarm, land, set mode |
| `/fmu/in/offboard_control_mode` | Bridge to PX4 | Offboard heartbeat |
| `/fmu/in/trajectory_setpoint` | Bridge to PX4 | Local NED setpoints |
| `/fmu/out/vehicle_status_v1` | PX4 to bridge | Arming, mode, failsafe, preflight |
| `/fmu/out/vehicle_local_position_v1` | PX4 to bridge | Position and velocity |
| `/fmu/out/vehicle_land_detected` | PX4 to bridge | Landed state |
| `/fmu/out/vehicle_odometry` | PX4 to bridge | EKF2 pose, velocity, angular rate, and variances when localization is enabled |

These names are bridge parameters, allowing multi-vehicle topic remapping
without changing mission or support nodes.

PX4 publishes `VehicleStatus` at about 2.4 Hz in the current SITL build, with
observed gaps slightly above 500 ms. The bridge therefore uses a 750 ms status
timeout while retaining a 500 ms timeout for high-rate local position and a
two-second timeout for one-Hz land detection.

## Headless SITL

The simulation compose startup sets `NAV_DLL_ACT=0` and `COM_ARM_SDCARD=0`.
This prevents absent QGroundControl and simulated FMU storage from blocking
arming. These overrides apply only to the SITL container; real-vehicle PX4
failsafe and storage checks are unchanged.

## Normalized Boundary

The bridge publishes `autonomy_interfaces/msg/VehicleState` and exposes typed
vehicle command services. Other packages do not depend on PX4 constants, topic
names, or QoS.

With `localization:=true`, the bridge publishes
`nav_msgs/msg/Odometry` on `localization/odom` and broadcasts its matching
TF. It uses PX4's DDS-synchronized measurement timestamp and the local
position validity flags. The default 500 ms vehicle-state timeout applies to
odometry sample freshness and the validity stream. See
[Coordinate Frames](02-architecture.md#coordinate-frames) for the frame tree.

## Offboard Loss Handling

The bridge streams fresh position setpoints at 10 Hz. After 500 ms without a
setpoint, it captures and streams the latest valid position for two seconds,
then commands landing. If local position is invalid, landing is immediate.
Landing remains latched until the vehicle is landed and a new explicit
offboard-mode request is accepted.

PX4 native failsafes remain enabled and authoritative.
