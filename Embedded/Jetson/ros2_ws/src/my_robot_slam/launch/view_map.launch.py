import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # 기본으로 사용할 지도 파일의 경로를 정의합니다.
    default_map_path = os.path.join(
        get_package_share_directory('my_robot_slam'), 'maps', 'my_map3.yaml')

    # Nav2 노드들은 'managed' 노드이므로, Lifecycle Manager가 필요합니다.
    lifecycle_nodes = ['map_server']

    return LaunchDescription([
        # 'map'이라는 이름의 런치 인자를 선언하여, 실행 시 다른 맵을 지정할 수 있게 합니다.
        DeclareLaunchArgument(
            'map',
            default_value=default_map_path,
            description='Full path to map file to load'
        ),

        # 1. Map Server 노드 실행
        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[{'yaml_filename': LaunchConfiguration('map')}]
        ),

        # 2. Lifecycle Manager 실행
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_map',
            output='screen',
            parameters=[{'autostart': True},
                        {'node_names': lifecycle_nodes}]
        ),

        # 3. RViz2 실행
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            # RViz 설정 파일을 로드 (rviz/view_map.rviz 파일이 존재해야 함)
            arguments=['-d', os.path.join(get_package_share_directory('my_robot_slam'), 'rviz', 'view_map.rviz')]
        ),

        # 4. Robot State Publisher 추가 (TF 트리 생성)
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[os.path.join(get_package_share_directory('my_robot'), 'urdf', 'robot.urdf')]
        )
    ])
