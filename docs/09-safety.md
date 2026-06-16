# Safety

The current safety design is for simulation and is not validated for real
flight.

## Current Safeguards

- Start requires fresh nominal vehicle and safety state.
- Before flight, connection, PX4 failsafe, position, or freshness faults block
  start without commanding land.
- During an active mission, the same faults produce a critical `LAND`
  directive.
- The bridge consumes critical land directives directly.
- Mission state timeouts and operator aborts enter `FAILSAFE`.
- A stale mission setpoint causes a two-second position hold followed by land.
- A stale setpoint without valid local position causes immediate land.
- In-air disarm requests are rejected.
- PX4 offboard-loss and onboard failsafes remain the final flight authority.

## Default Timing

| Parameter | Default |
|---|---:|
| Vehicle state freshness | 0.5 s |
| Safety status freshness | 1.0 s |
| Safety startup grace | 2.0 s |
| Position setpoint freshness | 0.5 s |
| Stale-setpoint hold | 2.0 s |

## Deferred To Week 4

- Geofence enforcement
- Return-to-home policy
- Battery simulation and battery failsafes
- Expanded mission-abort policy

Obstacle avoidance, formal safety analysis, and hardware validation also remain
future work.
