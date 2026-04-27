# Robot Car Repo

Repo-ready bundle of the Arduino sketch and Raspberry Pi ROS 2 package.

## Arduino
- `arduino/robot_car_controller.ino`

## Pi ROS 2 package
- `pi/robot_car_teleop/`

Nodes:
- `car_serial_driver`
- `wasd_teleop`
- `arrow_teleop` (experimental)

## Build
```bash
cd ~/ros2workspace
source /opt/ros/humble/setup.bash
colcon build --packages-select robot_car_teleop
source ~/ros2workspace/install/setup.bash
```

## Driver
```bash
ros2 run robot_car_teleop car_serial_driver --ros-args -p port:=/dev/ttyACM0 -p linear_scale:=255.0 -p angular_scale:=255.0
```

## WASD teleop
```bash
ros2 run robot_car_teleop wasd_teleop
```

## Stable fallback
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```
