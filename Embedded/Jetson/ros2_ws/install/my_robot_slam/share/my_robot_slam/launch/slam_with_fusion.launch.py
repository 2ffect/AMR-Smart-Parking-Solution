import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
# --- ▼▼▼ 1. 필요한 import문 추가 ▼▼▼ ---
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # --- 패키지 공유 디렉토리 경로 정의 (기존과 동일) ---
    my_robot_slam_share_dir = get_package_share_directory('my_robot_slam')
    ydlidar_ros2_driver_share_dir = get_package_share_directory('ydlidar_ros2_driver')

    # --- 설정 파일 경로 (기존과 동일) ---
    imu_filter_config = os.path.join(my_robot_slam_share_dir, 'config', 'imu_filter.yaml')
    cartographer_config_dir = os.path.join(my_robot_slam_share_dir, 'config')
    cartographer_config_basename = 'robot_slam.lua'
    rviz_config_file = os.path.join(my_robot_slam_share_dir, 'rviz', 'slam_config.rviz') # rviz 폴더로 경로 수정
    ydlidar_launch_file = os.path.join(ydlidar_ros2_driver_share_dir, 'launch', 'ydlidar_launch.py')

    # --- ▼▼▼ 2. 웹 리포터용 파라미터 변수 선언 (새로 추가) ▼▼▼ ---
    server_url = LaunchConfiguration('server_url', default='http://i13a207.p.ssafy.io:8000')
    grid_size = LaunchConfiguration('grid_size', default='1.0')

    return LaunchDescription([
        # --- ▼▼▼ 3. 웹 리포터용 파라미터 인자 선언 (새로 추가) ▼▼▼ ---
        DeclareLaunchArgument('server_url', default_value=server_url, description='URL of the WebSocket server'),
        DeclareLaunchArgument('grid_size', default_value=grid_size, description='Size of the grid cell in meters'),

        # --- 1. 센서 및 TF 관련 노드 (기존과 동일) ---
        Node(
            package='tf2_ros', executable='static_transform_publisher', name='static_tf_pub_imu',
            arguments=['-0.01', '0.0', '0.08', '0.0', '0.0', '3.14159', 'base_link', 'imu_link'],
            output='screen'
        ),
        Node(
            package='tf2_ros', executable='static_transform_publisher', name='static_tf_pub_laser',
            arguments=['-0.09', '0', '0.09', '3.14159', '0', '0', 'base_link', 'laser_frame'],
            output='screen'
        ),
        Node(
            package='mpu9250driver', executable='mpu9250driver', name='mpu9250', output='screen'
        ),
        Node(
            package='imu_filter_madgwick', executable='imu_filter_madgwick_node', name='imu_filter',
            output='screen', parameters=[imu_filter_config],
            remappings=[('imu/data_raw', '/imu/data_raw'), ('imu/data', '/imu/data')]
        ),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(ydlidar_launch_file)),
        Node(
            package='my_robot_slam', executable='simple_laser_filter', name='simple_laser_filter', output='screen'
        ),       
        
        # --- 2. SLAM 노드 (기존과 동일) ---
        Node(
            package='cartographer_ros', executable='cartographer_node', name='cartographer_node', output='screen',
            arguments=['-configuration_directory', cartographer_config_dir, '-configuration_basename', cartographer_config_basename],
            remappings=[('scan', '/scan_filtered'), ('imu', '/imu/data')]
        ),
        Node(
            package='cartographer_ros', executable='cartographer_occupancy_grid_node', name='cartographer_occupancy_grid_node',
            output='screen', arguments=['-resolution', '0.05']
        ),

        # --- ▼▼▼ 4. 웹 좌표 리포터 노드 추가 (새로 추가) ▼▼▼ ---
        Node(
            package='my_robot_slam',
            executable='grid_reporter', # setup.py에 등록한 이름
            name='grid_based_position_reporter',
            output='screen',
            parameters=[{
                'server_url': server_url, # 위에서 선언한 변수 사용
                'grid_size': grid_size,   # 위에서 선언한 변수 사용
            }]
        ),
        
        # --- 5. RViz 노드 (기존과 동일) ---
        Node(
            package='rviz2', executable='rviz2', name='rviz2', output='screen',
            arguments=['-d', rviz_config_file]
        ),
    ])
