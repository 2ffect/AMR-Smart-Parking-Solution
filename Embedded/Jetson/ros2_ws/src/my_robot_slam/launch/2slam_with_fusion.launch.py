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
    rf2o_laser_odometry_share_dir = get_package_share_directory('rf2o_laser_odometry')

    # --- 설정 파일 경로 ---
    # lidar filter
    lidar_filter_config = os.path.join(my_robot_slam_share_dir, 'config', 'laser_filter.yaml')

    # IMU 필터 설정
    imu_filter_config = os.path.join(my_robot_slam_share_dir, 'config', 'imu_filter.yaml')
    
    # EKF (robot_localization) 설정
    ekf_config_path = os.path.join(my_robot_slam_share_dir, 'config', 'ekf.yaml')
    
    # Cartographer 설정
    cartographer_config_dir = os.path.join(my_robot_slam_share_dir, 'config')
    cartographer_config_basename = 'robot_slam.lua'

    # --- 포함할 런치 파일 경로 ---
    ydlidar_launch_file = os.path.join(ydlidar_ros2_driver_share_dir, 'launch', 'ydlidar_launch.py')
    rf2o_launch_file = os.path.join(rf2o_laser_odometry_share_dir, 'launch', 'rf2o_laser_odometry.launch.py')

    return LaunchDescription([
        # --- 1. 센서 및 TF 관련 노드 ---
        # base_link -> imu_link 정적 TF 발행
        # 로봇의 실제 IMU 부착 위치에 맞게 x, y, z, roll, pitch, yaw 값을 수정하세요.
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_imu',
            arguments=['-0.01', '0.09', '0.0', '0', '0', '0', 'base_link', 'imu_link'],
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
        
        # --- 2. Odometry 및 센서 퓨전 노드 ---
        # RF2O Lidar Odometry 런치 파일 포함
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(rf2o_launch_file)
        ),

        # Robot Localization (EKF) 노드: IMU와 Lidar Odometry 퓨전
        # 이 노드가 융합된 Odometry를 '/odometry/filtered' 토픽으로 발행합니다.
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[ekf_config_path]
        ),

        # --- 3. SLAM 노드 ---
        # Cartographer 메인 SLAM 노드
        Node(
            package='cartographer_ros',
            executable='cartographer_node',
            name='cartographer_node',
            output='screen',
            arguments=['-configuration_directory', cartographer_config_dir,
                       '-configuration_basename', cartographer_config_basename],
            remappings=[
                ('scan', '/scan'),
                ('imu', '/imu/data'),
                # **핵심: EKF가 발행하는 융합된 odometry를 Cartographer의 입력으로 사용**
                ('odom', '/odometry/filtered') 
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
    ])
