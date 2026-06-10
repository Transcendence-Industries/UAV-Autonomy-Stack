from flight_controller_bridge.bridge_policy import (
    StaleSetpointAction,
    choose_setpoint_action,
)


def test_fresh_setpoint_streams():
    assert choose_setpoint_action(
        now=10.0,
        last_setpoint_time=9.8,
        stale_since=None,
        hold_available=True,
        setpoint_timeout_sec=0.5,
        hold_duration_sec=2.0,
    ) == StaleSetpointAction.STREAM


def test_stale_setpoint_holds_before_deadline():
    assert choose_setpoint_action(
        now=10.0,
        last_setpoint_time=9.0,
        stale_since=9.5,
        hold_available=True,
        setpoint_timeout_sec=0.5,
        hold_duration_sec=2.0,
    ) == StaleSetpointAction.HOLD


def test_stale_setpoint_lands_after_hold_deadline():
    assert choose_setpoint_action(
        now=12.0,
        last_setpoint_time=9.0,
        stale_since=9.5,
        hold_available=True,
        setpoint_timeout_sec=0.5,
        hold_duration_sec=2.0,
    ) == StaleSetpointAction.LAND


def test_stale_setpoint_without_position_lands_immediately():
    assert choose_setpoint_action(
        now=10.0,
        last_setpoint_time=9.0,
        stale_since=None,
        hold_available=False,
        setpoint_timeout_sec=0.5,
        hold_duration_sec=2.0,
    ) == StaleSetpointAction.LAND
