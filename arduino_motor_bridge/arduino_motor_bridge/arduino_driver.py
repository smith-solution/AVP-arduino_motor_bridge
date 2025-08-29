import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Vector3
import serial
import serial.tools.list_ports
import threading
import time

def find_default_port():
    # Try common Arduino ports
    candidates = ['/dev/ttyACM0', '/dev/ttyUSB0']
    for c in candidates:
        try:
            with serial.Serial(c, 9600, timeout=0.1) as s:
                return c
        except Exception:
            pass
    # Fallback: first ACM/USB
    for p in serial.tools.list_ports.comports():
        if 'ACM' in p.device or 'USB' in p.device:
            return p.device
    return None

class ArduinoBridge(Node):
    def __init__(self):
        super().__init__('arduino_bridge')

        self.declare_parameter('port', '')
        self.declare_parameter('baud', 9600)
        self.declare_parameter('send_hz', 20.0)  # 50 ms

        self.port = self.get_parameter('port').get_parameter_value().string_value
        self.baud = self.get_parameter('baud').get_parameter_value().integer_value
        self.period = 1.0 / float(self.get_parameter('send_hz').get_parameter_value().double_value)

        if not self.port:
            self.port = find_default_port()
        if not self.port:
            self.get_logger().warn('No serial port found automatically. Set param: port:=/dev/ttyACM0')
        else:
            self.get_logger().info(f'Using serial port: {self.port} @ {self.baud}')

        self.ser = None
        self.lock = threading.Lock()

        # Latest command (defaults)
        self.angle = 0
        self.left = 0
        self.right = 0
        self.last_rx = time.time()

        # Subscriber: /drive_cmd (Vector3: x=angle, y=left, z=right)
        self.sub = self.create_subscription(Vector3, '/drive_cmd', self.cb_cmd, 10)

        # Periodic sender
        self.timer = self.create_timer(self.period, self.tick)

    def open_serial(self):
        if self.ser and self.ser.is_open:
            return True
        if not self.port:
            return False
        try:
            self.ser = serial.Serial(self.port, self.baud, timeout=0.1)
            # Give Arduino time to reset
            time.sleep(2.0)
            self.get_logger().info('Serial opened.')
            return True
        except Exception as e:
            self.get_logger().warn(f'Open serial failed: {e}')
            self.ser = None
            return False

    def cb_cmd(self, msg: Vector3):
        with self.lock:
            # Clamp to Arduino expectations
            a = int(round(msg.x))
            l = int(round(msg.y))
            r = int(round(msg.z))
            if a > 7: a = 7
            if a < -7: a = -7
            if l > 255: l = 255
            if l < -255: l = -255
            if r > 255: r = 255
            if r < -255: r = -255
            self.angle, self.left, self.right = a, l, r
            self.last_rx = time.time()

    def format_line(self, a, l, r):
        # Matches your Arduino parser: 's<int> l<int> r<int>\n'
        return f's{a} l{l} r{r}\n'.encode('ascii')

    def tick(self):
        # Reconnect if needed
        if not self.open_serial():
            return

        # Watchdog: if no new cmd for > 1.0 s, send stop (0,0)
        with self.lock:
            stale = (time.time() - self.last_rx) > 1.0
            a = self.angle
            l = 0 if stale else self.left
            r = 0 if stale else self.right

        line = self.format_line(a, l, r)

        try:
            self.ser.write(line)
        except Exception as e:
            self.get_logger().warn(f'Write failed: {e}. Will retry...')
            try:
                self.ser.close()
            except Exception:
                pass
            self.ser = None

def main():
    rclpy.init()
    node = ArduinoBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node.ser:
            try:
                node.ser.close()
            except Exception:
                pass
        node.destroy_node()
        rclpy.shutdown()
