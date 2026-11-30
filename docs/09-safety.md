# Safety

The current safety design is for simulation and is not validated for real
flight.

## Current Safeguards

- Start requires fresh nominal vehicle and safety state.
- Before flight, connection, PX4 failsafe, position, or freshness faults block
  start without commanding land.
- During active flight, stale vehicle state, lost telemetry, PX4 failsafe,
  critical battery, or invalid local position produce a critical `LAND`
  directive.
- Geofence breaches and low battery produce `RETURN_HOME` when local position
  is valid.
- Return-home flies over the captured local NED home position at the configured
  height above home, then transitions to landing.
- The bridge consumes critical land directives directly.
- Mission state timeouts enter `FAILSAFE`.
- Operator abort defaults to `FAILSAFE` land and can be configured to
  `return_home`.
- A stale mission setpoint causes a two-second position hold followed by land.
- A stale setpoint without valid local position causes immediate land.
- In-air disarm requests are rejected.
- PX4 offboard-loss and onboard failsafes remain the final flight authority.

## Recovery Priority

When multiple conditions are active, the most conservative action wins:

1. Stale vehicle state or lost vehicle telemetry: `LAND`
2. PX4 failsafe: `LAND`
3. Critical battery: `LAND`
4. Invalid local position: `LAND`
5. Geofence breach: `RETURN_HOME`
6. Low battery: `RETURN_HOME`
7. Operator abort: configured action, default `LAND`
8. Nominal state: `NONE`

If return-home cannot run because home or local position is unavailable, the
mission manager degrades to failsafe land.
Once landing begins, landing and disarming take precedence over a continuing
return-home request. A critical land directive can still enter failsafe.

## Geofence

The geofence is centered on the mission home position published in
`mission/status`. Home is captured from the local-NED takeoff origin when the
mission starts. The safety manager enforces horizontal radius and positive
height-above-home bounds only after takeoff, during waypoint, pause, or
return-home states.

Default safety parameters live in
`ros_ws/src/autonomy_support/config/system.yaml`:

```yaml
safety_manager:
  ros__parameters:
    geofence_enabled: true
    geofence_max_radius_m: 25.0
    geofence_min_altitude_m: 1.0
    geofence_max_altitude_m: 20.0
```

Runtime position remains local NED, so height above home is computed as
`home_z - vehicle_z`.

## Battery

Battery state is project-owned for now and carried on `vehicle/state`:

- `battery_connected`
- `battery_percentage`
- `battery_warning`

The bridge exposes simulation hooks on:

- `simulation/battery_percentage` (`std_msgs/Float32`, range `0.0..1.0`)
- `simulation/battery_connected` (`std_msgs/Bool`)

PX4 `BatteryStatus` mapping is still deferred.

Default thresholds:

```yaml
safety_manager:
  ros__parameters:
    battery_low_threshold: 0.30
    battery_critical_threshold: 0.15
```

Low battery returns home. Critical battery lands immediately.

## Default Timing

| Parameter | Default |
|---|---:|
| Vehicle state freshness | 0.5 s |
| Safety status freshness | 1.0 s |
| Safety startup grace | 2.0 s |
| Position setpoint freshness | 0.5 s |
| Stale-setpoint hold | 2.0 s |

## Known Limitations

Obstacle avoidance, formal safety analysis, and hardware validation also remain
future work.
