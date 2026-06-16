# autonomy_interfaces

ROS2 interface package for project-owned messages and services.

Runtime packages communicate through these interfaces instead of sharing PX4
message types or package-private data structures.

## Messages

- `VehicleState`: normalized bridge output
- `PositionSetpoint`: local NED mission setpoint
- `MissionStatus`: current mission lifecycle state
- `MissionEvent`: mission transition and command event stream
- `SafetyStatus`: current safety evaluation
- `SafetyDirective`: requested response to a safety condition

## Services

- `MissionCommand`: shared request/response contract for mission services
- `VehicleCommand`: shared request/response contract for vehicle commands
- `SetControlMode`: bridge control-mode request without exposing PX4 constants

The full mission-manager interface contract is recorded in
[../../../MISSION_MANAGER_INTERFACE_DESIGN.md](../../../MISSION_MANAGER_INTERFACE_DESIGN.md).
