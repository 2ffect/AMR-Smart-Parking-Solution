import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    my_robot_slam_share_dir = get_package_share_directory('my_robot_slam')
    ydlidar_ros2_driver_share_dir = get_package_share_directory('ydlidar_ros2_driver')

    map_file_path = os.path.join(my_robot_slam_share_dir, 'maps', 'my_map.yaml')
    # rviz_config_file = os.path.join(my_robot_slam_share_dir, 'rviz', 'localization.rviz')
    ydlidar_launch_file = os.path.join(ydlidar_ros2_driver_share_dir, 'launch', 'ydlidar_launch.py')
    imu_filter_config = os.path.join(my_robot_slam_share_dir, 'config', 'imu_filter.yaml')

    lifecycle_nodes = ['map_server', 'amcl']

    return LaunchDescription([
        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[{'yaml_filename': map_file_path}]
        ),
        Node(
            package='rf2o_laser_odometry',
            executable='rf2o_laser_odometry_node',
            name='rf2o_laser_odometry_node',
            output='screen',
            parameters=[{
                'laser_scan_topic': '/scan',
                'odom_topic': '/odom_rf2o',
                'publish_tf': True,  # True로 설정해야 odom -> base_link TF가 발행됨
                'base_frame_id': 'base_link',
                'odom_frame_id': 'odom',
                'freq': 10.0, # Odometry 발행 빈도
            }]
        ),
        Node(
            package='nav2_amcl',
            executable='amcl',
            name='amcl',
            output='screen',
            parameters=[{
                'use_sim_time': False,
                'odom_frame_id': 'odom',
                'base_frame_id': 'base_link',
                'global_frame_id': 'map',
                'min_particles': 500, 'max_particles': 2000,
                'update_min_d': 0.25, 'update_min_a': 0.5,
                'transform_tolerance': 0.5,
            }]
        ),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(ydlidar_launch_file)),
        Node(package='mpu9250driver', executable='mpu9250driver', name='mpu9250'),
        Node(
            package='imu_filter_madgwick',
            executable='imu_filter_madgwick_node',
            name='imu_filter',
            parameters=[imu_filter_config]
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_imu',
            arguments=['-0.01', '0.0', '0.08', '0.0', '0.0', '3.14159', 'base_link', 'imu_link'],
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_laser',
            arguments=['-0.09', '0', '0.09', '3.14159', '0', '0', 'base_link', 'laser_frame'],
        ),
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_localization',
            output='screen',
            parameters=[{'autostart': True},  # 'autastart' -> 'autostart' 로 수정됨!
                        {'node_names': lifecycle_nodes}]
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            # arguments=['-d', rviz_config_file]
        )
    ])
