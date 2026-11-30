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


def position_above_home(home_position, altitude):
    x, y, z = home_position
    return x, y, z - altitude


def abort_target(abort_action, return_home_available):
    if abort_action == "return_home" and return_home_available:
        return "return_home"
    if abort_action == "return_home":
        return "unavailable"
    return "land"
