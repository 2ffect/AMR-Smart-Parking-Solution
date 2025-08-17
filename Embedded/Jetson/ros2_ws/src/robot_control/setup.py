from setuptools import setup
from glob import glob

package_name = 'robot_control'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # ⬇️ launch/*.launch.py 전부 포함 (존재하지 않는 파일 참조 방지)
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        # ⬇️ 선택: config 폴더도 패키징하고 싶다면 (yaml 파일 배포)
        ('share/' + package_name + '/config', glob('config/*')),    
        ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@example.com',
    description='EC2 plan 연동 + Nav2 실행 + 상태 토픽 퍼블리시',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'task_coordinator = robot_control.task_coordinator:main',
            'ec2_bridge = robot_control.ec2_bridge:main',
            ],
    },
)

