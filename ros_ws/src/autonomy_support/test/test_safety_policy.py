from types import SimpleNamespace

from autonomy_support.safety_policy import safety_reasons, safety_response


def vehicle(**overrides):
    values = {
        "connected": True,
        "failsafe": False,
        "local_position_valid": True,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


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
