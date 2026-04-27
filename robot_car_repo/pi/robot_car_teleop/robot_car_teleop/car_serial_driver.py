#!/usr/bin/env python3

import os
import time
import serial
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class CarSerialDriver(Node):
    def __init__(self):
        super().__init__('car_serial_driver')
        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('baud', 9600)
        self.declare_parameter('max_motor_cmd', 255)
        self.declare_parameter('linear_scale', 180.0)
        self.declare_parameter('angular_scale', 120.0)
        self.declare_parameter('arc_turn_factor', 0.45)
        self.declare_parameter('use_servo', False)

        self.port = self.get_parameter('port').value
        self.baud = int(self.get_parameter('baud').value)
        self.max_motor_cmd = int(self.get_parameter('max_motor_cmd').value)
        self.linear_scale = float(self.get_parameter('linear_scale').value)
        self.angular_scale = float(self.get_parameter('angular_scale').value)
        self.arc_turn_factor = float(self.get_parameter('arc_turn_factor').value)
        self.use_servo = bool(self.get_parameter('use_servo').value)

        self.get_logger().info(f'PARAMS port={self.port} baud={self.baud} use_servo={self.use_servo}')
        self.ser = serial.Serial(self.port, self.baud, timeout=1)
        time.sleep(2.0)
        self.ser.reset_input_buffer()
        self.ser.reset_output_buffer()
        self.get_logger().info(f'Opened {self.port}')
        self.subscription = self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.get_logger().info('Ready: listening to /cmd_vel')

    def clamp(self, value):
        return int(max(-self.max_motor_cmd, min(self.max_motor_cmd, value)))

    def send(self, msg):
        line = (msg + ';').encode()
        self.get_logger().info(f'ABOUT TO SEND: {line.decode()}')
        os.write(self.ser.fileno(), line)
        self.get_logger().info(f'SENT: {line.decode()}')

    def cmd_vel_callback(self, msg):
        self.get_logger().info(f'CALLBACK linear={msg.linear.x} angular={msg.angular.z}')
        linear = msg.linear.x
        angular = msg.angular.z

        if self.use_servo:
            throttle = self.clamp(linear * self.linear_scale)
            servo = int(max(-90, min(90, angular * 35)))
            self.get_logger().info(f'SERVO MODE throttle={throttle} servo={servo}')
            self.send(f"MOT:1,{throttle}")
            self.send(f"MOT:2,{-throttle}")
            self.send(f"SRV:{servo}")
            return

        linear_cmd = linear * self.linear_scale
        angular_cmd = angular * self.angular_scale

        if abs(linear) < 1e-6 and abs(angular) > 1e-6:
            left = -angular_cmd
            right = angular_cmd
        elif abs(linear) > 1e-6 and abs(angular) > 1e-6:
            if angular > 0:
                left = linear_cmd * self.arc_turn_factor
                right = linear_cmd
            else:
                left = linear_cmd
                right = linear_cmd * self.arc_turn_factor
        else:
            left = linear_cmd
            right = linear_cmd

        left = self.clamp(left)
        right = self.clamp(right)
        self.get_logger().info(f'DIFF MODE left={left} right={right}')
        self.send(f"MOT:1,{left}")
        self.send(f"MOT:2,{-right}")

    def destroy_node(self):
        try:
            os.write(self.ser.fileno(), b'MOT:1,0;')
            os.write(self.ser.fileno(), b'MOT:2,0;')
            self.ser.close()
        except Exception:
            pass
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = CarSerialDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
