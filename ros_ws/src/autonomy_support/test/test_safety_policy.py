from types import SimpleNamespace

from autonomy_support.safety_policy import (
    battery_reasons,
    geofence_reasons,
    recovery_action,
    safety_reasons,
    safety_response,
)


def vehicle(**overrides):
    values = {
        "connected": True,
        "failsafe": False,
        "local_position_valid": True,
        "position": point(0.0, 0.0, -5.0),
        "battery_connected": True,
        "battery_percentage": 1.0,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def point(x, y, z):
    return SimpleNamespace(x=x, y=y, z=z)


def test_preflight_fault_warns_without_landing():
    reasons = safety_reasons(vehicle(connected=False), True)
    assert safety_response(reasons, active_flight=False) == (
        "warning",
        "none",
    )


def test_active_flight_fault_is_critical_land():
    reasons = safety_reasons(vehicle(failsafe=True), True)
    assert safety_response(reasons, active_flight=True) == (
        "critical",
        "land",
    )


def test_stale_vehicle_state_is_a_fault():
    assert safety_reasons(vehicle(), False) == ["vehicle_state_stale"]


def test_nominal_state_has_no_directive():
    reasons = safety_reasons(vehicle(), True)
    assert safety_response(reasons, active_flight=True) == (
        "nominal",
        "none",
    )


def test_geofence_accepts_position_inside_bounds():
    reasons = geofence_reasons(
        vehicle(position=point(3.0, 4.0, -5.0)),
        point(0.0, 0.0, 0.0),
        enabled=True,
        max_radius_m=10.0,
        min_altitude_m=1.0,
        max_altitude_m=8.0,
    )
    assert reasons == []


def test_geofence_rejects_radius_breach():
    reasons = geofence_reasons(
        vehicle(position=point(11.0, 0.0, -5.0)),
        point(0.0, 0.0, 0.0),
        enabled=True,
        max_radius_m=10.0,
        min_altitude_m=1.0,
        max_altitude_m=8.0,
    )
    assert reasons == ["geofence_radius_breach"]


def test_geofence_rejects_altitude_breaches():
    low = geofence_reasons(
        vehicle(position=point(0.0, 0.0, -0.2)),
        point(0.0, 0.0, 0.0),
        enabled=True,
        max_radius_m=10.0,
        min_altitude_m=1.0,
        max_altitude_m=8.0,
    )
    high = geofence_reasons(
        vehicle(position=point(0.0, 0.0, -9.0)),
        point(0.0, 0.0, 0.0),
        enabled=True,
        max_radius_m=10.0,
        min_altitude_m=1.0,
        max_altitude_m=8.0,
    )
    assert low == ["geofence_altitude_low"]
    assert high == ["geofence_altitude_high"]


def test_low_battery_returns_home_and_critical_battery_lands():
    assert battery_reasons(
        vehicle(battery_percentage=0.25),
        low_threshold=0.30,
        critical_threshold=0.15,
    ) == ["low_battery"]
    assert battery_reasons(
        vehicle(battery_percentage=0.10),
        low_threshold=0.30,
        critical_threshold=0.15,
    ) == ["critical_battery"]
    assert recovery_action(["low_battery"]) == "return_home"
    assert recovery_action(["critical_battery"]) == "land"


def test_land_priority_overrides_return_home_reasons():
    reasons = ["low_battery", "px4_failsafe", "geofence_radius_breach"]
    assert recovery_action(reasons) == "land"
    assert safety_response(reasons, active_flight=True) == (
        "critical",
        "land",
    )


def test_invalid_position_degrades_recovery_to_land():
    reasons = safety_reasons(
        vehicle(local_position_valid=False, battery_percentage=0.25),
        True,
        battery_low_threshold=0.30,
        battery_critical_threshold=0.15,
    )
    assert "local_position_invalid" in reasons
    assert "low_battery" in reasons
    assert safety_response(reasons, active_flight=True) == (
        "critical",
        "land",
    )
