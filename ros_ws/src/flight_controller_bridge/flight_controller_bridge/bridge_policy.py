from enum import Enum


class StaleSetpointAction(Enum):
    STREAM = "stream"
    HOLD = "hold"
    LAND = "land"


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
