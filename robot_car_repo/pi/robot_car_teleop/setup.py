from setuptools import setup

package_name = 'robot_car_teleop'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools', 'pyserial'],
    zip_safe=True,
    maintainer='user',
    description='robot car teleop',
    entry_points={
        'console_scripts': [
            'car_serial_driver = robot_car_teleop.car_serial_driver:main',
            'arrow_teleop = robot_car_teleop.arrow_teleop:main',
            'wasd_teleop = robot_car_teleop.wasd_teleop:main',
        ],
    },
)
