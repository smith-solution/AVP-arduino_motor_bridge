import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Vector3
import math
import time

class Demo(Node):
    def __init__(self):
        super().__init__('drive_demo')
        self.pub = self.create_publisher(Vector3, '/drive_cmd', 10)
        self.t0 = time.time()
        self.timer = self.create_timer(0.05, self.tick)  # 20 Hz

    def tick(self):
        t = time.time() - self.t0
        # Angle: sweep -3..+3
        angle = int(3 * math.sin(0.5 * t))
        # Speeds: gentle forward, then reverse every 6s
        phase = int(t) // 6
        s = 120 if phase % 2 == 0 else -120
        msg = Vector3(x=float(angle), y=float(s), z=float(s))
        self.pub.publish(msg)

def main():
    rclpy.init()
    node = Demo()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
