from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='robot_control',
            executable='task_coordinator',
            name='task_coordinator',
            output='screen',
            parameters=[
                {'move_rate_hz': 20.0},
                {'tol_m': 0.04},
                {'vmax_xy.x': 0.25}, {'vmax_xy.y': 0.25},
                {'kp_xy.x': 1.2}, {'kp_xy.y': 1.2},
                {'cmd_vel_topic': '/cmd_vel'},
                {'tf_map_frame': 'map'},
                {'tf_base_frame': 'base_link'},
                # Lift(필요시 수정): PCA9685 addr 기본 0x60
                {'lift.bus': 1}, {'lift.addr': 0x60},
                {'lift.freq': 50}, {'lift.channel': 0},
                {'lift.min_us': 1000.0}, {'lift.max_us': 2000.0},
                {'lift.step_deg': 3.0}, {'lift.step_delay': 0.02},
            ],
        )
    ])

