uint8 NONE=0
uint8 HOLD=1
uint8 LAND=2
uint8 RETURN_HOME=3
uint8 TERMINATE=4

uint8 NOMINAL=0
uint8 WARNING=1
uint8 CRITICAL=2

std_msgs/Header header
uint8 action
uint8 severity
string reason
