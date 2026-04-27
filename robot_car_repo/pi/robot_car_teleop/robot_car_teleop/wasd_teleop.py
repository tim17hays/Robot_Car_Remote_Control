#!/usr/bin/env python3

import sys
import termios
import tty
import select
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class WasdTeleop(Node):
    def __init__(self):
        super().__init__('wasd_teleop')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.05, self.loop)
        self.fd = sys.stdin.fileno()
        self.old_settings = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)
        self.drive = 0
        self.steer = 0
        print("WASD teleop")
        print("w = forward mode")
        print("s = backward mode")
        print("a = steer left / turn left")
        print("d = steer right / turn right")
        print("x = stop")
        print("space = straighten wheels / cancel steer")
        print("Ctrl-C to quit")

    def get_key(self):
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1)
        return None

    def publish_cmd(self):
        msg = Twist()
        if self.drive == 0:
            msg.linear.x = 0.0
            msg.angular.z = float(self.steer)
        else:
            msg.linear.x = float(self.drive)
            msg.angular.z = float(self.steer)
        self.pub.publish(msg)

    def loop(self):
        key = self.get_key()
        if key == 'w':
            self.drive = 1
        elif key == 's':
            self.drive = -1
        elif key == 'a':
            self.steer = 1
        elif key == 'd':
            self.steer = -1
        elif key == ' ':
            self.steer = 0
        elif key == 'x':
            self.drive = 0
            self.steer = 0
        self.publish_cmd()

    def destroy_node(self):
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = WasdTeleop()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.drive = 0
        node.steer = 0
        node.publish_cmd()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
