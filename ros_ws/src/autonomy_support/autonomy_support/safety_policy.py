import math


LAND_REASONS = {
    "vehicle_state_stale",
    "vehicle_disconnected",
    "px4_failsafe",
    "critical_battery",
    "local_position_invalid",
}
RETURN_HOME_REASONS = {
    "geofence_radius_breach",
    "geofence_altitude_low",
    "geofence_altitude_high",
    "low_battery",
}


def safety_reasons(
    vehicle,
    vehicle_fresh,
    *,
    home_position=None,
    geofence_enabled=False,
    geofence_max_radius_m=0.0,
    geofence_min_altitude_m=0.0,
    geofence_max_altitude_m=0.0,
    battery_low_threshold=0.0,
    battery_critical_threshold=0.0,
):
    if vehicle is None or not vehicle_fresh:
        return ["vehicle_state_stale"]

    reasons = []
    if not vehicle.connected:
        reasons.append("vehicle_disconnected")
    if vehicle.failsafe:
        reasons.append("px4_failsafe")
    if not vehicle.local_position_valid:
        reasons.append("local_position_invalid")
    reasons.extend(
        geofence_reasons(
            vehicle,
            home_position,
            enabled=geofence_enabled,
            max_radius_m=geofence_max_radius_m,
            min_altitude_m=geofence_min_altitude_m,
            max_altitude_m=geofence_max_altitude_m,
        )
    )
    reasons.extend(
        battery_reasons(
            vehicle,
            low_threshold=battery_low_threshold,
            critical_threshold=battery_critical_threshold,
        )
    )
    return reasons


def safety_response(reasons, active_flight):
    if not reasons:
        return "nominal", "none"
    if not active_flight:
        return "warning", "none"
    action = recovery_action(reasons)
    severity = "critical" if action == "land" else "warning"
    return severity, action


def recovery_action(reasons):
    reason_set = set(reasons)
    if reason_set & LAND_REASONS:
        return "land"
    if reason_set & RETURN_HOME_REASONS:
        return "return_home"
    return "land" if reason_set else "none"


def geofence_reasons(
    vehicle,
    home_position,
    *,
    enabled,
    max_radius_m,
    min_altitude_m,
    max_altitude_m,
):
    if not enabled:
        return []
    if (
        home_position is None
        or not vehicle.local_position_valid
        or not _finite_position(vehicle.position)
        or not _finite_position(home_position)
    ):
        return []

    dx = float(vehicle.position.x) - float(home_position.x)
    dy = float(vehicle.position.y) - float(home_position.y)
    radius = math.hypot(dx, dy)
    height = float(home_position.z) - float(vehicle.position.z)

    reasons = []
    if max_radius_m > 0.0 and radius > max_radius_m:
        reasons.append("geofence_radius_breach")
    if height < min_altitude_m:
        reasons.append("geofence_altitude_low")
    if max_altitude_m > 0.0 and height > max_altitude_m:
        reasons.append("geofence_altitude_high")
    return reasons


def battery_reasons(vehicle, *, low_threshold, critical_threshold):
    if not getattr(vehicle, "battery_connected", True):
        return ["critical_battery"]
    percentage = float(getattr(vehicle, "battery_percentage", 1.0))
    if not math.isfinite(percentage):
        return []
    if percentage <= critical_threshold:
        return ["critical_battery"]
    if percentage <= low_threshold:
        return ["low_battery"]
    return []


def _finite_position(position):
    return all(
        math.isfinite(float(value))
        for value in (position.x, position.y, position.z)
    )
