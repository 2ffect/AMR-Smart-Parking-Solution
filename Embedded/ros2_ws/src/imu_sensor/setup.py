# imu_sensor/setup.py

from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'imu_sensor'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # 런치 파일을 포함시키기 위한 설정
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools', 'ahrs', 'mpu9250_jmdev', 'numpy'], # 필요한 라이브러리
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your@email.com',
    description='Inertial Navigation with MPU9250 and AHRS',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            # '실행파일_이름 = 패키지이름.파이썬파일_이름:main' 형식
            'imu_sensor_node = inertial_nav.inertial_nav_node:main',
        ],
    },
)
