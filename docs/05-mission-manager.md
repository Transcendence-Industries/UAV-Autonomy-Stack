# Mission Manager

The `mission_manager` package owns high-level mission policy and has no
dependency on `px4_msgs`.

## Responsibilities

- Consume normalized `vehicle/state` and `safety/status`
- Capture takeoff origin X/Y from fresh vehicle state
- Publish takeoff, waypoint, and pause-hold position setpoints
- Provide typed start, pause, resume, and abort services
- Publish typed mission status and transition events
- Request arm, disarm, land, and offboard mode from the bridge

## Mission States

`IDLE`, `WAITING_FOR_VEHICLE`, `READY`, `ARMING`, `TAKEOFF`,
`WAYPOINT_MISSION`, `PAUSED`, `LANDING`, `DISARMING`, `COMPLETE`, and
`FAILSAFE`.

Each transition records a reason in `mission/status` and `mission/events`.

## Services

All mission services use `autonomy_interfaces/srv/MissionCommand`:

| Service | Purpose |
|---|---|
| `mission/start` | Start from a healthy `READY` or `COMPLETE` state |
| `mission/pause` | Hold current local position |
| `mission/resume` | Resume waypoint progression when safety is nominal |
| `mission/abort` | Enter failsafe landing |

## Readiness

Mission start requires fresh vehicle and safety messages, connected PX4,
valid local position, a landed/disarmed vehicle, and nominal safety status.
After start is accepted, the mission publishes the takeoff setpoint and requests
offboard mode. The bridge does not send the arm command until PX4 reports that
preflight checks pass.

Default freshness values are defined in
`autonomy_support/config/system.yaml`.

## Configuration

Mission waypoints remain in
`ros_ws/src/mission_manager/configs/mission.yaml`. Coordinates use local NED,
so altitude above the origin has negative Z.
