from flight_controller_bridge.bridge_policy import (
    StaleSetpointAction,
    choose_setpoint_action,
    telemetry_connected,
)


def test_connection_allows_slower_land_detection_updates():
    assert telemetry_connected(
        now=10.0,
        last_status_time=9.95,
        last_position_time=9.99,
        last_land_time=9.1,
        vehicle_status_timeout_sec=0.75,
        position_timeout_sec=0.5,
        land_detected_timeout_sec=2.0,
    )


def test_connection_rejects_stale_land_detection():
    assert not telemetry_connected(
        now=10.0,
        last_status_time=9.95,
        last_position_time=9.99,
        last_land_time=7.9,
        vehicle_status_timeout_sec=0.75,
        position_timeout_sec=0.5,
        land_detected_timeout_sec=2.0,
    )


def test_connection_allows_observed_vehicle_status_interval():
    assert telemetry_connected(
        now=10.0,
        last_status_time=9.496,
        last_position_time=9.99,
        last_land_time=9.1,
        vehicle_status_timeout_sec=0.75,
        position_timeout_sec=0.5,
        land_detected_timeout_sec=2.0,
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
