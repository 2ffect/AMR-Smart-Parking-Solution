import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    # 내 패키지의 공유 디렉토리 경로
    my_robot_slam_share_dir = get_package_share_directory('my_robot_slam')

    # imu_filter_madgwick 설정 파일 경로
    imu_filter_config = os.path.join(
        my_robot_slam_share_dir,
        'config',
        'imu_filter.yaml'
    )

    # RViz 설정 파일 경로
    rviz_config_file = os.path.join(
        my_robot_slam_share_dir,
        'rviz',
        'imu_test.rviz' # 이 파일은 RViz에서 설정 저장 후 생성됩니다.
    )

    # EKF 설정 파일 경로
    ekf_config_path = os.path.join(
        my_robot_slam_share_dir,
        'config',
        'ekf.yaml'
    )

    # ydlidar launch 파일 경로 
    ydlidar_launch_file = os.path.join(
        get_package_share_directory('ydlidar_ros2_driver'),
        'launch',
        'ydlidar_launch.py'
    )

    rf2o_launch_file = os.path.join(
        get_package_share_directory('rf2o_laser_odometry'),
        'launch',
        'rf2o_laser_odometry.launch.py'
    )

    return LaunchDescription([
        # 1. TF 발행기: base_link -> imu_link 변환
        # 이 변환 정보가 있어야 RViz가 IMU의 위치를 알 수 있습니다.
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_imu',
            arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'imu_link'],
            output='screen'
        ),

        # laser_frame의 경우 ydlidar_driver 노드에 정의되어 있음 센서의 위치에 따라 조정 필요.

        # 2. MPU9250 드라이버 노드 (raw 데이터 발행)
        Node(
            package='mpu9250driver',
            executable='mpu9250driver',
            name='mpu9250',
            output='screen',
        ),

        # 3. Madgwick 필터 노드 (필터링된 데이터 발행)
        Node(
            package='imu_filter_madgwick',
            executable='imu_filter_madgwick_node',
            name='imu_filter',
            output='screen',
            parameters=[imu_filter_config],
            remappings=[
                ('imu/data_raw', '/imu/data_raw'),
                ('imu/data', '/imu/data'),
            ]
        ),


        # 4. ydlidar
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(ydlidar_launch_file)
        ),

        # 5. rf2o lidar odometry
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(rf2o_launch_file)
        ),


        # 4. robot localization : imu + liDAR rf2o -> expand kalman filter -> position
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[ekf_config_path]
        ),


        # 5. RViz2 실행
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_file]
        ),
    ])
