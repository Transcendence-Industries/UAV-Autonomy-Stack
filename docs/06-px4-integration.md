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

These names are bridge parameters, allowing multi-vehicle topic remapping
without changing mission or support nodes.

## Normalized Boundary

The bridge publishes `autonomy_interfaces/msg/VehicleState` and exposes typed
vehicle command services. Other packages do not depend on PX4 constants, topic
names, or QoS.

## Offboard Loss Handling

The bridge streams fresh position setpoints at 10 Hz. After 500 ms without a
setpoint, it captures and streams the latest valid position for two seconds,
then commands landing. If local position is invalid, landing is immediate.
Landing remains latched until the vehicle is landed and a new explicit
offboard-mode request is accepted.

PX4 native failsafes remain enabled and authoritative.
