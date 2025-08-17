import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    my_robot_share_dir = get_package_share_directory('my_robot')
    ydlidar_share_dir = get_package_share_directory('ydlidar_ros2_driver')

    imu_filter_config = os.path.join(my_robot_share_dir, 'config', 'imu_filter.yaml')
    ydlidar_launch_file = os.path.join(ydlidar_share_dir, 'launch', 'ydlidar_launch.py')
    urdf_file = os.path.join(my_robot_share_dir, 'urdf', 'robot.urdf')
    
    robot_description_raw = xacro.process_file(urdf_file).toxml()

    with open(urdf_file, 'r') as infp:
        robot_description = infp.read()

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}]
        ),
        Node(
            package='mpu9250driver',
            executable='mpu9250driver',
            name='mpu9250',
            output='screen',
        ),
        Node(
            package='imu_filter_madgwick',
            executable='imu_filter_madgwick_node',
            name='imu_filter',
            output='screen',
            parameters=[imu_filter_config],
            remappings=[
                ('imu/data_raw', '/imu/data_raw'),
                ('imu/data', '/imu/data')
            ]
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(ydlidar_launch_file)
        ),
        Node(
            package='my_robot_slam',
            executable='simple_laser_filter',
            name='simple_laser_filter',
            output='screen'
        ),
        Node(
            package='rf2o_laser_odometry',
            executable='rf2o_laser_odometry_node',
            name='rf2o_laser_odometry',
            output='screen',
            parameters=[{
                'laser_scan_topic' : '/scan_filtered',
                'odom_topic' : '/odom_rf2o',
                'publish_tf' : False,
                'base_frame_id' : 'base_link',
                'odom_frame_id' : 'odom',
                'init_pose_from_topic' : '',
                'freq' : 30.0}],
        ),
#        Node(
#            package='robot_state_publisher',
#            executable='robot_state_publisher',
#            name='robot_state_publisher',
#            output='screen',
#            parameters=[{
#                'robot_description': robot_description_raw,
#                'use_sim_time': use_sim_time
#                }]
#            ),
##        Node(
#          package='robot_localization', executable='ekf_node', name='ekf_odom', output='screen',
#          parameters=[{
#            'frequency': 30.0, 'two_d_mode': True, 'publish_tf': False,
#            'map_frame': 'map', 'odom_frame': 'odom', 'base_link_frame': 'base_link',
#            'world_frame': 'odom',
#            'odom0': '/odom_rf2o',
#            'odom0_config': [True,True,False, False,False,False,
#                            False,False,False, False,False,False],
#            'imu0': '/imu/data',
#            'imu0_config': [False,False,False, False,False,True,
#                            False,False,False, False,False,True],
#          }],
#        )
#
 ])

