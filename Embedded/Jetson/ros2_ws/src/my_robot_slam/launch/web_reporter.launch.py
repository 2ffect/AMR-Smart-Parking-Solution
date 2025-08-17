from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # server_url 파라미터를 런치 시점에 지정할 수 있도록 선언
        DeclareLaunchArgument(
            'server_url',
            default_value='http://i13a207.p.ssafy.io:8000',
            description='URL of the WebSocket server on EC2'
        ),
        # grid_size 파라미터를 런치 시점에 지정할 수 있도록 선언
        DeclareLaunchArgument(
            'grid_size',
            default_value='1.0',
            description='Size of the grid cell in meters'
        ),
        
        # grid_based_position_reporter 노드를 실행
        Node(
            package='my_robot_slam',
            executable='grid_reporter', # setup.py에 등록할 이름
            name='grid_based_position_reporter',
            output='screen',
            parameters=[{
                'server_url': LaunchConfiguration('server_url'),
                'grid_size': LaunchConfiguration('grid_size'),
            }]
        ),
    ])
