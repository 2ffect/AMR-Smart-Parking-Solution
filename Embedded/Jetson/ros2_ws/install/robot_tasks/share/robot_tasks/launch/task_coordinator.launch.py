#!/usr/bin/env python3
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg = LaunchConfiguration('pkg')
    grid_yaml = LaunchConfiguration('grid_yaml')
    cmd_vel_topic = LaunchConfiguration('cmd_vel_topic')
    map_frame = LaunchConfiguration('map_frame')
    base_frame = LaunchConfiguration('base_frame')

    return LaunchDescription([
        DeclareLaunchArgument('pkg', default_value='robot_tasks'),
        DeclareLaunchArgument('grid_yaml', default_value='/home/jetson-a207/ros2_ws/src/robot_tasks/config/grid_points.yaml'),  # set to your YAML path
        DeclareLaunchArgument('cmd_vel_topic', default_value='/cmd_vel'),
        DeclareLaunchArgument('map_frame', default_value='map'),
        DeclareLaunchArgument('base_frame', default_value='base_link'),

        Node(
            package=pkg,
            executable='task_coordinator',  # console_scripts entry point name
            name='task_coordinator',
            output='screen',
            parameters=[
                {'grid_map_yaml': grid_yaml},
                {'cmd_vel_topic': cmd_vel_topic},
                {'tf_map_frame': map_frame},
                {'tf_base_frame': base_frame},
                {'tol_m': 0.04},
                {'move_rate_hz': 20.0},
                {'vmax_xy.x': 0.25},
                {'vmax_xy.y': 0.25},
                {'kp_xy.x': 1.2},
                {'kp_xy.y': 1.2},
                # Lift params (adjust to your board)
                {'lift.bus': 1},
                {'lift.addr': 0x60},
                {'lift.freq': 50},
                {'lift.channel': 0},
                {'lift.min_us': 1000.0},
                {'lift.max_us': 2000.0},
                {'lift.step_deg': 3.0},
                {'lift.step_delay': 0.02},
            ],
            remappings=[
                # Keep /grid, /pd, /state_check as defaults. Remap here if needed.
            ],
        )
    ])
