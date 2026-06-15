from enum import Enum


class StaleSetpointAction(Enum):
    STREAM = "stream"
    HOLD = "hold"
    LAND = "land"


def telemetry_connected(
    now,
    last_status_time,
    last_position_time,
    last_land_time,
    vehicle_status_timeout_sec,
    position_timeout_sec,
    land_detected_timeout_sec,
):
    return (
        last_status_time is not None
        and now - last_status_time <= vehicle_status_timeout_sec
        and last_position_time is not None
        and now - last_position_time <= position_timeout_sec
        and last_land_time is not None
        and now - last_land_time <= land_detected_timeout_sec
    )


def choose_setpoint_action(
    now,
    last_setpoint_time,
    stale_since,
    hold_available,
    setpoint_timeout_sec,
    hold_duration_sec,
):
    if (
        last_setpoint_time is not None
        and now - last_setpoint_time <= setpoint_timeout_sec
    ):
        return StaleSetpointAction.STREAM
    if not hold_available:
        return StaleSetpointAction.LAND
    if stale_since is None or now - stale_since < hold_duration_sec:
        return StaleSetpointAction.HOLD
    return StaleSetpointAction.LAND
