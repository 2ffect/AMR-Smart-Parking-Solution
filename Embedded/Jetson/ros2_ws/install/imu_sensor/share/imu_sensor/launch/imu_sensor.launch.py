from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='imu_sensor',
            executable='imu_sensor_node',
            name='imu_sensor_node',
            output='screen',
            parameters=[{
                'cal_samples': 1000,
                'dt_target': 0.01,
                'madgwick_beta': 0.05,
                'zupt_thresh_g': 0.08,
                'odom_frame_id': 'odom_inertial',
                'base_frame_id': 'base_inertial'
            }]
        )
    ])
