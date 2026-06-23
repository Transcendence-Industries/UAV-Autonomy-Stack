def ready_to_fly(vehicle, vehicle_fresh, safety, safety_fresh):
    return bool(
        vehicle_fresh
        and vehicle
        and vehicle.connected
        and vehicle.local_position_valid
        and not vehicle.failsafe
        and safety_fresh
        and safety
        and safety.healthy
        and safety.severity == safety.NOMINAL
    )


def ready_to_start(vehicle, vehicle_fresh, safety, safety_fresh):
    return ready_to_fly(
        vehicle, vehicle_fresh, safety, safety_fresh
    ) and bool(
        not vehicle.armed
        and vehicle.landed
    )


def takeoff_target(vehicle, takeoff_altitude):
    if vehicle is None or not vehicle.local_position_valid:
        return None
    return (
        float(vehicle.position.x),
        float(vehicle.position.y),
        -abs(float(takeoff_altitude)),
    )


def abort_target(abort_action, return_home_available):
    if abort_action == "return_home" and return_home_available:
        return "return_home"
    if abort_action == "return_home":
        return "unavailable"
    return "land"
