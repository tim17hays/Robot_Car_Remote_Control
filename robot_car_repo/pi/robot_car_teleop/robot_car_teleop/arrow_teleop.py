#!/usr/bin/env python3

import sys
import termios
import tty
import select
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class ArrowTeleop(Node):
    def __init__(self):
        super().__init__('arrow_teleop')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.05, self.loop)
        self.linear = 0.0
        self.angular = 0.0
        self.last_key_time = time.time()
        self.timeout_sec = 0.25
        self.fd = sys.stdin.fileno()
        self.old_settings = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)

    def get_key(self):
        if select.select([sys.stdin], [], [], 0)[0]:
            c1 = sys.stdin.read(1)
            if c1 == '\x1b' and select.select([sys.stdin], [], [], 0)[0]:
                c2 = sys.stdin.read(1)
                if c2 == '[' and select.select([sys.stdin], [], [], 0)[0]:
                    c3 = sys.stdin.read(1)
                    return c3
            return c1
        return None

    def publish_cmd(self, linear, angular):
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular
        self.pub.publish(msg)

    def loop(self):
        key = self.get_key()
        if key == 'A':
            self.linear = 1.0
            self.angular = 0.0
            self.last_key_time = time.time()
        elif key == 'B':
            self.linear = -1.0
            self.angular = 0.0
            self.last_key_time = time.time()
        elif key == 'D':
            self.linear = 0.0
            self.angular = 1.0
            self.last_key_time = time.time()
        elif key == 'C':
            self.linear = 0.0
            self.angular = -1.0
            self.last_key_time = time.time()

        if time.time() - self.last_key_time > self.timeout_sec:
            self.linear = 0.0
            self.angular = 0.0

        self.publish_cmd(self.linear, self.angular)

    def destroy_node(self):
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = ArrowTeleop()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.publish_cmd(0.0, 0.0)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
