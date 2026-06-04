# Mission Manager

The `mission_manager` package owns the current high-level autonomous mission
logic. It runs as a ROS2 node and communicates with PX4 through `px4_msgs`
topics exposed by Micro XRCE-DDS.

## Responsibilities

- Wait for PX4 telemetry and local position validity
- Accept explicit mission control service calls
- Arm and enter offboard mode
- Command takeoff and waypoint setpoints
- Pause by holding current position
- Land and disarm at mission completion
- Enter failsafe landing on abort, timeout, PX4 failsafe, or telemetry loss

## Mission States

- `IDLE`
- `WAITING_FOR_PX4`
- `READY`
- `ARMING`
- `TAKEOFF`
- `WAYPOINT_MISSION`
- `PAUSED`
- `LANDING`
- `DISARMING`
- `COMPLETE`
- `FAILSAFE`

## Services

All mission-control services use `std_srvs/srv/Trigger`.

| Service | Purpose |
|---|---|
| `/mission_manager/start` | Start a mission from `READY` or `COMPLETE` |
| `/mission_manager/pause` | Pause an active waypoint mission |
| `/mission_manager/resume` | Resume from `PAUSED` |
| `/mission_manager/abort` | Enter failsafe landing from an active mission state |

## Telemetry

Telemetry is published as JSON on:

```text
/mission_manager/telemetry
```

The payload currently includes mission state, current waypoint index, service
availability booleans, PX4 connection/arming/landing state, failsafe status,
preflight-check state, local-position validity, and local NED position/velocity.

## Configuration

Default mission configuration:

```text
ros_ws/src/mission_manager/configs/mission.yaml
```

The mission config currently supports:

| Key | Meaning |
|---|---|
| `mission.takeoff_altitude` | Positive takeoff altitude in meters |
| `mission.waypoint_acceptance_radius` | Distance threshold for waypoint completion |
| `mission.state_timeout_sec` | Timeout for active mission states |
| `mission.waypoints` | Local NED waypoints as `[x, y, z]` |
| `mission.land_after_mission` | Whether to land after final waypoint |

Waypoints use PX4 local NED convention. Altitude above the origin is represented
by negative `z` values.

## Launch

```bash
ros2 launch mission_manager mission_manager.launch.py
```

The launch file passes the installed default `mission.yaml` as the
`mission_config` parameter.

## Documentation TODO

Add sequence diagrams for start, pause/resume, abort, and failsafe behavior once
the mission manager API stabilizes.
