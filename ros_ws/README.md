# ROS Workspace

## px4_msgs

### Build

- `cd ros_ws/`
- `colcon build --packages-select px4_msgs`

## mission_manager

### Build

- `cd ros_ws/`
- `colcon build --packages-select mission_manager`

### Execution

- `cd ros_ws/`
- `source install/setup.bash`
- `ros2 launch mission_manager mission_manager.launch.py`
