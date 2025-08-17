from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    server = LaunchConfiguration('server')

    return LaunchDescription([
        DeclareLaunchArgument(
            'server',
            default_value='http://localhost:8000',
            description='EC2 base URL (e.g., http://host:8000)'
        ),

        Node(
            package='robot_control',
            executable='ec2_bridge',
            name='ec2_bridge',
            output='screen',
            arguments=['--server', server],  # ← 중요: 여기서 --server 전달
        )
    ])

