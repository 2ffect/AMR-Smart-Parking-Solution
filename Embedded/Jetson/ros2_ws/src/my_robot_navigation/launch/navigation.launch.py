from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    carto_config_dir = LaunchConfiguration('carto_config_dir')
    carto_config_basename = LaunchConfiguration('carto_config_basename')
    pbstream_file = LaunchConfiguration('pbstream_file')
    nav2_params_file = LaunchConfiguration('nav2_params_file')
    scan_topic = LaunchConfiguration('scan_topic')

    use_sim_time = LaunchConfiguration('use_sim_time')
    use_map_from_pbstream = LaunchConfiguration('use_map_from_pbstream')
    carto_provides_odom = LaunchConfiguration('carto_provides_odom')

    decls = [
        DeclareLaunchArgument('carto_config_dir', default_value='/home/jetson-a207/ros2_ws/install/my_robot_navigation/share/my_robot_navigation/config'),
        DeclareLaunchArgument('carto_config_basename', default_value='mecanum_localization.lua'),
        DeclareLaunchArgument('pbstream_file', default_value='/home/jetson-a207/my_map/map_final.pbstream'),
        DeclareLaunchArgument('nav2_params_file', default_value='/home/jetson-a207/ros2_ws/install/my_robot_navigation/share/my_robot_navigation/config/nav2_params.yaml'),
        DeclareLaunchArgument('scan_topic', default_value='/scan'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('use_map_from_pbstream', default_value='true'),
        DeclareLaunchArgument('carto_provides_odom', default_value='true'),
    ]

    # --- Cartographer node (pure localization with pbstream) ---
    cartographer_node = Node(
        package='cartographer_ros',
        executable='cartographer_node',
        name='cartographer_node',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        arguments=[
            '-configuration_directory', carto_config_dir,
            '-configuration_basename', carto_config_basename,
            '-load_state_filename', pbstream_file,
        ],
        remappings=[
            ('scan', '/scan_filtered'),
            ('imu', '/imu/data'),
        ],
    )

    # --- Occupancy grid publisher from pbstream (acts as map_server replacement) ---
    occupancy_grid_node = Node(
        package='cartographer_ros',
        executable='cartographer_occupancy_grid_node',
        name='cartographer_occupancy_grid_node',
        output='screen',
        parameters=[
            {'use_sim_time': use_sim_time},
            {'resolution': 0.05},            # adjust for your map resolution
            {'publish_period_sec': 1.0},
        ],
        condition=None,  # launched, but we will gate via lifecycle manager names
    )

    # --- Nav2 core servers (no AMCL, no map_server) ---
    controller_server = Node(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        output='screen',
        parameters=[nav2_params_file, {'use_sim_time': use_sim_time}],
    )

    planner_server = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[nav2_params_file, {'use_sim_time': use_sim_time}],
    )

    smoother_server = Node(
        package='nav2_smoother',
        executable='smoother_server',
        name='smoother_server',
        output='screen',
        parameters=[nav2_params_file, {'use_sim_time': use_sim_time}],
    )

    bt_navigator = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        parameters=[nav2_params_file, {'use_sim_time': use_sim_time}],
    )

    behavior_server = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        output='screen',
        parameters=[nav2_params_file, {'use_sim_time': use_sim_time}],
    )

    waypoint_follower = Node(
        package='nav2_waypoint_follower',
        executable='waypoint_follower',
        name='waypoint_follower',
        output='screen',
        parameters=[nav2_params_file, {'use_sim_time': use_sim_time}],
    )

    velocity_smoother = Node(
        package='nav2_velocity_smoother',
        executable='velocity_smoother',
        name='velocity_smoother',
        output='screen',
        parameters=[nav2_params_file, {'use_sim_time': use_sim_time}],
    )

    # --- Lifecycle Manager (only for the nodes we launched) ---
    lifecycle_nodes = [
        'controller_server',
        'planner_server',
        'smoother_server',
        'bt_navigator',
        'behavior_server',
        'waypoint_follower',
        'velocity_smoother',
        # Include the occupancy_grid_node as well so it follows lifecycle transitions
        #'cartographer_occupancy_grid_node',
    ]

    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[
            {'use_sim_time': use_sim_time},
            {'autostart': True},
            {'bond_timeout': 0.0},
            {'node_names': lifecycle_nodes},
        ],
    )

    # Build the LaunchDescription
    nodes = [
        *decls,
        cartographer_node,
        occupancy_grid_node,
        controller_server,
        planner_server,
        smoother_server,
        bt_navigator,
        behavior_server,
        waypoint_follower,
        velocity_smoother,
        lifecycle_manager,
    ]

    return LaunchDescription(nodes)

