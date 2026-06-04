# ROS Workspace

## Modules

### px4_msgs

TODO: Documentation

### mission_manager

TODO: Documentation

## Manual Build & Execution

- **Build**
    - `cd ros_ws/`
    - `colcon build --packages-select px4_msgs`
    - `colcon build --packages-select mission_manager`
- **Execution**
    - `cd ros_ws/`
    - `source install/setup.bash`
    - `ros2 launch mission_manager mission_manager.launch.py`
