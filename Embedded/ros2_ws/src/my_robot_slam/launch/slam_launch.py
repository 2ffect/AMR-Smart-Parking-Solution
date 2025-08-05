import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    # 각 패키지의 공유 디렉토리 경로 가져오기
    ydlidar_ros2_driver_share_dir = get_package_share_directory('ydlidar_ros2_driver')
    ros2_mpu9250_driver_share_dir = get_package_share_directory('mpu9250driver')
    my_robot_slam_share_dir = get_package_share_directory('my_robot_slam')
     
    # Cartographer 설정 파일 경로
    cartographer_config_file = os.path.join(my_robot_slam_share_dir, 'config', 'robot_slam.lua')


    # imu_filter_madgwick 설정 파일 경로
    imu_filter_config = os.path.join(
            get_package_share_directory('my_robot_slam'),
            'config',
            'imu_filter.yaml'
        )

    return LaunchDescription([
        
        # 정적 변환 게시 2: base_link -> imu_link
        # 주의: arguments의 숫자 6개(x, y, z, roll, pitch, yaw)를 직접 측정한 값으로 수정하세요.
        
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_imu',
            arguments=['0.0', '-0.02', '0.08', '0', '0', '0', 'base_link', 'imu_link'],
            output='screen'
        ),

        # YDLIDAR 드라이버 런치 파일 포함
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(ydlidar_ros2_driver_share_dir, 'launch', 'ydlidar_launch.py')
            )
        ),

        # MPU9250 드라이버 런치 파일 포함
        #IncludeLaunchDescription(
        #    PythonLaunchDescriptionSource(
        #        os.path.join(ros2_mpu9250_driver_share_dir, 'launch', 'mpu9250driver_launch.py')
        #    )
        #),

        Node(
            package='mpu9250driver',
            executable='mpu9250driver',
            name='mpu9250',
            output='screen',
        ),

        # imu_filter_madgwick 노드
        Node(
            package='imu_filter_madgwick',
            executable='imu_filter_madgwick_node',
            name='imu_filter',
            output='screen',
            parameters=[imu_filter_config],
            remappings=[
                ('/imu/data_raw', '/imu/data_raw'),
                ('/imu/data', '/imu/data')
            ]
        ),

        # Cartographer 노드
        Node(
            package='cartographer_ros',
            executable='cartographer_node',
            name='cartographer_node',
            output='screen',
            arguments=['-configuration_directory', os.path.join(my_robot_slam_share_dir, 'config'),
                       '-configuration_basename', 'robot_slam.lua'],
            remappings=[
                ('scan', '/scan'),
                ('imu', '/imu/data')
            ]
        ),

        # Cartographer 점유 격자 노드
        Node(
            package='cartographer_ros',
            executable='cartographer_occupancy_grid_node',
            name='cartographer_occupancy_grid_node',
            output='screen',
            arguments=['-resolution', '0.05']
        ),
    ])
