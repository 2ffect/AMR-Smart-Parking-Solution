from setuptools import setup, find_packages  # find_packages 추가
from glob import glob
import os

package_name = 'robot_tasks'

setup(
    name=package_name,
    version='0.0.1',
    # 패키지 폴더가 없다면 packages=[] 대신 py_modules 사용
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='YOUR_NAME',
    maintainer_email='you@example.com',
    description='Grid axis-by-axis mover + lift control',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            # 'robot_tastks' -> 'robot_tasks' 오타 수정
            'task_coordinator = robot_tasks.task_coordinator_2:main',
        ],
    },
)
