import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'my_robot_slam'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*.launch.py'))),
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*.*'))),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jetson-a207', # 작성자 정보는 맞게 수정하세요
    maintainer_email='user@todo.todo', # 작성자 정보는 맞게 수정하세요
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'simple_laser_filter = my_robot_slam.simple_laser_filter:main',
            'grid_reporter = my_robot_slam.grid_based_position_reporter:main',
        ],
    },
)
