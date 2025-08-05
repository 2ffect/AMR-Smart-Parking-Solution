import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    # --- 패키지 공유 디렉토리 경로 정의 ---
    my_robot_slam_share_dir = get_package_share_directory('my_robot_slam')
    ydlidar_ros2_driver_share_dir = get_package_share_directory('ydlidar_ros2_driver')

    # --- 설정 파일 경로 ---
    # lidar filter
    lidar_filter_config = os.path.join(my_robot_slam_share_dir, 'config', 'laser_filter.yaml')

    # IMU 필터 설정
    imu_filter_config = os.path.join(my_robot_slam_share_dir, 'config', 'imu_filter.yaml')
    
    # Cartographer 설정
    cartographer_config_dir = os.path.join(my_robot_slam_share_dir, 'config')
    cartographer_config_basename = 'robot_slam.lua'

    # Rviz2
    rviz_config_file = os.path.join(my_robot_slam_share_dir, 'config', 'slam_config.rviz')

    # --- 포함할 런치 파일 경로 ---
    ydlidar_launch_file = os.path.join(ydlidar_ros2_driver_share_dir, 'launch', 'ydlidar_launch.py')

    return LaunchDescription([
        # --- 1. 센서 및 TF 관련 노드 ---
        # base_link -> imu_link 정적 TF 발행
        # 로봇의 실제 IMU 부착 위치에 맞게 x, y, z, roll, pitch, yaw 값을 수정하세요.
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_imu',
            arguments=['-0.01', '0.0', '0.08', '0.0', '0.0', '3.14159', 'base_link', 'imu_link'],
            output='screen'
        ),

        # base_link -> laser_frame
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_laser',
            arguments=['-0.09', '0', '0.09', '3.14159', '0', '0', 'base_link', 'laser_frame'],
            output='screen'
        ),

        # MPU9250 IMU 드라이버 노드
        Node(
            package='mpu9250driver',
            executable='mpu9250driver',
            name='mpu9250',
            output='screen',
        ),

        # Madgwick IMU 필터 노드
        Node(
            package='imu_filter_madgwick',
            executable='imu_filter_madgwick_node',
            name='imu_filter',
            output='screen',
            parameters=[imu_filter_config],
            remappings=[
                ('imu/data_raw', '/imu/data_raw'), # mpu9250driver가 발행하는 토픽 이름
                ('imu/data', '/imu/data')
            ]
        ),

        # YDLIDAR 드라이버 런치 파일 포함
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(ydlidar_launch_file)
        ),

        Node(
            package='my_robot_slam',
            executable='simple_laser_filter',
            name='simple_laser_filter',
            output='screen'
        ),       
        
        # --- 2. SLAM 노드 ---
        # Cartographer 메인 SLAM 노드
        Node(
            package='cartographer_ros',
            executable='cartographer_node',
            name='cartographer_node',
            output='screen',
            arguments=['-configuration_directory', cartographer_config_dir,
                       '-configuration_basename', cartographer_config_basename],
            remappings=[
                #('scan', '/scan'),
                ('scan', '/scan_filtered'),
                ('imu', '/imu/data'),
                # **핵심: EKF가 발행하는 융합된 odometry를 Cartographer의 입력으로 사용**
                #('odom', '/odometry/filtered') 
                #('odom', '/odom_rf2o')
            ]
        ),

        
        # Cartographer Occupancy Grid 노드 (지도 생성용)
        Node(
            package='cartographer_ros',
            executable='cartographer_occupancy_grid_node',
            name='cartographer_occupancy_grid_node',
            output='screen',
            arguments=['-resolution', '0.05']
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_file]
        ),


    ])
