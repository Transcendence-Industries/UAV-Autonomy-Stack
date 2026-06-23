std_msgs/Header header

bool connected
bool armed
bool landed
bool offboard_enabled
bool failsafe
bool preflight_checks_pass
bool local_position_valid

uint8 nav_state
geometry_msgs/Point position
geometry_msgs/Vector3 velocity

bool battery_connected
float32 battery_percentage
uint8 battery_warning

float32 status_age_sec
float32 position_age_sec
float32 land_detected_age_sec
