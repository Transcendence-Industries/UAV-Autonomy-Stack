uint8 NOMINAL=0
uint8 WARNING=1
uint8 CRITICAL=2

std_msgs/Header header
uint8 severity
bool healthy
string[] active_reasons
