# Safety

This document tracks safety assumptions, current safeguards, and known
limitations.

## Current Scope

The current system is intended for simulation. It should not be treated as a
validated real-world flight stack.

## Current Safeguards

- Mission starts only after PX4 telemetry and local position are available.
- Mission start is explicit through `/mission_manager/start`.
- Mission state timeouts transition to `FAILSAFE`.
- PX4-reported failsafe transitions to `FAILSAFE`.
- Telemetry loss during a started mission transitions to `FAILSAFE`.
- Abort service transitions to `FAILSAFE`.
- `FAILSAFE` commands landing and disarming after landed detection.

## Known Limitations

- No geofence implementation yet.
- No return-to-home behavior yet.
- No battery simulation hooks yet.
- No obstacle avoidance yet.
- No formal safety case or hardware flight validation.
- Mission waypoints are static and trusted after config validation.

## Documentation TODO

Expand this into a real safety design document as geofence, return-to-home,
battery handling, health monitoring, and real hardware constraints are added.
