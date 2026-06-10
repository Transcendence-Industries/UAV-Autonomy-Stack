def safety_reasons(vehicle, vehicle_fresh):
    if vehicle is None or not vehicle_fresh:
        return ["vehicle_state_stale"]

    reasons = []
    if not vehicle.connected:
        reasons.append("vehicle_disconnected")
    if vehicle.failsafe:
        reasons.append("px4_failsafe")
    if not vehicle.local_position_valid:
        reasons.append("local_position_invalid")
    return reasons


def safety_response(reasons, active_flight):
    if not reasons:
        return "nominal", "none"
    if active_flight:
        return "critical", "land"
    return "warning", "none"
