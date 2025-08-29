from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='arduino_motor_bridge',
            executable='arduino_driver',
            name='arduino_driver',
            output='screen',
            parameters=[
                {'port': '/dev/ttyACM0'},  # change if needed
                {'baud': 9600},
                {'send_hz': 20.0},
            ],
        ),
        # Demo publisher (optional)
        # Node(package='arduino_motor_bridge', executable='drive_demo', name='drive_demo')
    ])
