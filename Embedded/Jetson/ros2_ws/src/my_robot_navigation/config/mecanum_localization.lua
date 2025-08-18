-- Cartographer 2D Pure Localization for mecanum + IMU + 2D LiDAR
-- Tested pattern for ROS 2 + cartographer_ros
--
-- KEY IDEAS
--  - Pure localization against a prebuilt .pbstream map
--  - No wheel odometry (use_odometry = false)
--  - IMU used for better yaw stability (tracking_frame = "imu_link")
--  - Cartographer publishes TFs; tune provide_odom_frame per your stack
--
-- FRAME CONVENTION (match your robot exactly)
--  map_frame       = "map"
--  odom_frame      = "odom"
--  published_frame = "base_link"        -- Cartographer outputs poses in this frame
--  tracking_frame  = "imu_link"         -- Or "base_link" if you don't feed IMU
--  Make sure static TFs exist: base_link <-> laser_frame, base_link <-> imu_link

include "map_builder.lua"
include "trajectory_builder.lua"

options = {
  map_builder = MAP_BUILDER,
  trajectory_builder = TRAJECTORY_BUILDER,

  map_frame = "map",
  tracking_frame = "imu_link",          -- set to your IMU frame (or "base_link")
  published_frame = "base_link",
  odom_frame = "odom",

  -- If true, Cartographer also publishes odom->base_link (continuous, non-loop-closed)
  provide_odom_frame = true,             -- set false if some other node publishes odom TF
  publish_frame_projected_to_2d = true,

  use_odometry = false,                  -- no wheel encoders
  use_nav_sat = false,
  use_landmarks = false,

  num_laser_scans = 1,
  num_multi_echo_laser_scans = 0,
  num_subdivisions_per_laser_scan = 1,
  num_point_clouds = 0,

  lookup_transform_timeout_sec = 0.2,
  submap_publish_period_sec = 0.5,
  pose_publish_period_sec = 0.05,
  trajectory_publish_period_sec = 0.05,

  rangefinder_sampling_ratio = 1.,
  odometry_sampling_ratio = 1.,
  fixed_frame_pose_sampling_ratio = 1.,
  imu_sampling_ratio = 1.,
  landmarks_sampling_ratio = 1.,
}

-- Use 2D
MAP_BUILDER.use_trajectory_builder_2d = true


TRAJECTORY_BUILDER.pure_localization_trimmer = {
	max_submaps_to_keep = 3,
}

-- ===== 2D Trajectory Builder Tuning =====
TRAJECTORY_BUILDER_2D.use_imu_data = true          -- set false if you don't feed IMU to cartographer

-- LiDAR model (YDLIDAR X4PRO typical usable range ~8–10 m; adjust to your unit)
TRAJECTORY_BUILDER_2D.min_range = 0.12
TRAJECTORY_BUILDER_2D.max_range = 10.0             -- set to your reliable max
TRAJECTORY_BUILDER_2D.missing_data_ray_length = 8.0

-- Accumulate exactly one scan per update (good for 2D Lidar)
TRAJECTORY_BUILDER_2D.num_accumulated_range_data = 1

-- Motion filter (drop redundant scans)
TRAJECTORY_BUILDER_2D.motion_filter.max_time_seconds = 0.5
TRAJECTORY_BUILDER_2D.motion_filter.max_distance_meters = 0.05
TRAJECTORY_BUILDER_2D.motion_filter.max_angle_radians = 0.05

-- Real-time correlative scan matching (helps without wheel odom; CPU ↑)
TRAJECTORY_BUILDER_2D.use_online_correlative_scan_matching = true
TRAJECTORY_BUILDER_2D.real_time_correlative_scan_matcher.linear_search_window = 0.15
TRAJECTORY_BUILDER_2D.real_time_correlative_scan_matcher.angular_search_window = 0.35
TRAJECTORY_BUILDER_2D.real_time_correlative_scan_matcher.translation_delta_cost_weight = 1e-1
TRAJECTORY_BUILDER_2D.real_time_correlative_scan_matcher.rotation_delta_cost_weight = 1e-1

-- Ceres scan matcher for fine alignment
TRAJECTORY_BUILDER_2D.ceres_scan_matcher.translation_weight = 5.0
TRAJECTORY_BUILDER_2D.ceres_scan_matcher.rotation_weight = 4.0
TRAJECTORY_BUILDER_2D.ceres_scan_matcher.ceres_solver_options.max_num_iterations = 20


-- Submaps
TRAJECTORY_BUILDER_2D.submaps.num_range_data = 90
TRAJECTORY_BUILDER_2D.submaps.grid_options_2d.resolution = 0.05

-- ===== Pose Graph / Constraints =====
POSE_GRAPH.optimize_every_n_nodes = 20               -- faster loop-closure updates for localization
POSE_GRAPH.constraint_builder.min_score = 0.65
POSE_GRAPH.constraint_builder.global_localization_min_score = 0.7


-- Optional: slightly stronger IMU priors for yaw stability (2D)
POSE_GRAPH.optimization_problem.acceleration_weight = 1.0
POSE_GRAPH.optimization_problem.rotation_weight = 1.0

return options

