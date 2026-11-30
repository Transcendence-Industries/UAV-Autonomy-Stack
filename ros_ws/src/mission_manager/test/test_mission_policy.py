from types import SimpleNamespace

from mission_manager.mission_policy import (
    abort_target,
    position_above_home,
    ready_to_start,
)


def vehicle(**overrides):
    values = {
        "connected": True,
        "local_position_valid": True,
        "failsafe": False,
        "armed": False,
        "landed": True,
        "preflight_checks_pass": True,
        "position": SimpleNamespace(x=3.0, y=4.0, z=-0.1),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def safety(**overrides):
    values = {"healthy": True, "severity": 0, "NOMINAL": 0}
    values.update(overrides)
    return SimpleNamespace(**values)


def test_start_requires_nominal_fresh_inputs():
    assert ready_to_start(vehicle(), True, safety(), True)
    assert not ready_to_start(vehicle(), False, safety(), True)
    assert not ready_to_start(vehicle(), True, safety(healthy=False), True)
    assert not ready_to_start(
        vehicle(local_position_valid=False), True, safety(), True
    )


def test_start_rejects_armed_vehicle():
    assert not ready_to_start(vehicle(armed=True), True, safety(), True)


def test_start_allows_bridge_to_establish_offboard_before_preflight_passes():
    assert ready_to_start(
        vehicle(preflight_checks_pass=False), True, safety(), True
    )


def test_position_above_home_uses_captured_local_altitude():
    assert position_above_home((3.0, 4.0, 0.0), 5.0) == (3.0, 4.0, -5.0)
    assert position_above_home((3.0, 4.0, -0.5), 5.0) == (3.0, 4.0, -5.5)


def test_abort_policy_maps_land_and_return_home():
    assert abort_target("land", return_home_available=True) == "land"
    assert abort_target("return_home", return_home_available=True) == (
        "return_home"
    )
    assert abort_target("return_home", return_home_available=False) == (
        "unavailable"
    )
