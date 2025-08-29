from setuptools import setup

package_name = 'arduino_motor_bridge'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    # data_files=[
    #     ('share/ament_index/resource_index/packages',
    #      ['resource/' + package_name]),
    #     ('share/' + package_name, ['package.xml']),
    #     ('share/' + package_name + '/launch', ['launch/bridge.launch.py']),
    # ],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/arduino_motor_bridge']),
        ('share/arduino_motor_bridge', ['package.xml']),
        ('share/arduino_motor_bridge/launch', ['launch/bridge.launch.py']),
    ]
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@example.com',
    description='ROS2 -> Arduino serial bridge for steering & motor speeds',
    license='MIT',
    entry_points={
        'console_scripts': [
            'arduino_driver = arduino_motor_bridge.arduino_driver:main',
            'drive_demo = arduino_motor_bridge.drive_demo:main',
        ],
    },
)
