import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'my_robot_navigation'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # launch 폴더의 모든 .launch.py 파일을 설치하도록 설정
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*.launch.py'))),
        # config 폴더의 모든 .yaml 파일을 설치하도록 설정
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*.yaml'))),
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*.lua'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jetson-a207',
    maintainer_email='bmj426@gmail.com',
    description='ROS 2 navigation package for my_robot',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        ],
    },
)
