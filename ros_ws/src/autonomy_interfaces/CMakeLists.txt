cmake_minimum_required(VERSION 3.8)
project(autonomy_interfaces)

find_package(ament_cmake REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/MissionEvent.msg"
  "msg/MissionStatus.msg"
  "msg/PositionSetpoint.msg"
  "msg/SafetyDirective.msg"
  "msg/SafetyStatus.msg"
  "msg/VehicleState.msg"
  "srv/MissionCommand.srv"
  "srv/SetControlMode.srv"
  "srv/VehicleCommand.srv"
  DEPENDENCIES geometry_msgs std_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
