#!/usr/bin/env python3
"""
Task Coordinator for small-grid point-to-point moves (mecanum) + lift control (PCA9685 servo)

What it does
------------
- Subscribes:
  * /grid  (std_msgs/String): target cell key like "2-1" or "0-2"
  * /pd    (std_msgs/String): "pickup" or "drop"
- Publishes:
  * /state_check (std_msgs/String): IDLE, MOVING_X, MOVING_Y, PICKUP, DROP, DONE
  * /cmd_vel (geometry_msgs/Twist): to drive the robot along X/Y, one axis at a time
- Reads current robot pose from TF: map -> base_link
- Moves axis-by-axis to within tolerance (default 0.04 m) of the target
- Drives a lift via PCA9685. 0° = down, 180° = up, with smooth stepping.

Parameters (declare via ROS params or defaults)
---------------------------------------------
- grid_map_yaml  (str): Path to YAML file containing grid points mapping (see format below)
- move_rate_hz   (float): Control loop rate (default 20.0)
- tol_m          (float): Position tolerance in meters (default 0.04)
- vmax_xy        ([float,float]): [max_vx, max_vy] m/s for axis moves (default [0.25, 0.25])
- kp_xy          ([float,float]): Proportional gains for axis control (default [1.2, 1.2])
- cmd_vel_topic  (str): cmd_vel topic (default "/cmd_vel")
- tf_map_frame   (str): (default "map")
- tf_base_frame  (str): (default "base_link")
- lift.bus       (int): I2C bus (default 1)
- lift.addr      (int): PCA9685 address (default 0x60)
- lift.freq      (int): PWM freq Hz (default 50)
- lift.channel   (int): Servo channel 0-15 (default 0)
- lift.min_us    (float): 0° pulse width (default 1000.0)
- lift.max_us    (float): 180° pulse width (default 2000.0)
- lift.step_deg  (float): step per iteration (default 3.0)
- lift.step_delay(float): delay per step seconds (default 0.02)

Grid YAML format example (grid_map_yaml)
---------------------------------------
grid_points:
  "0-0": {x: 0.502, y: 0.525, yaw_deg: 176.115}
  "1-0": {x: 0.464, y: 0.239, yaw_deg: 174.926}
  "2-0": {x: 0.422, y: -0.066, yaw_deg: 176.471}
  "3-0": {x: 0.396, y: -0.361, yaw_deg: 176.062}
  "3-1": {x: -0.057, y: -0.289, yaw_deg: 174.610}
  "2-1": {x: -0.026, y: -0.003, yaw_deg: 175.274}
  "1-1": {x: 0.008, y: 0.291, yaw_deg: 175.148}
  "0-1": {x: 0.065, y: 0.581, yaw_deg: 176.522}
  "0-2": {x: -0.399, y: 0.631, yaw_deg: 176.481}
  "1-2": {x: -0.430, y: 0.337, yaw_deg: 175.702}
  "2-2": {x: -0.465, y: 0.040, yaw_deg: 175.256}
  "3-2": {x: -0.522, y: -0.241, yaw_deg: 174.261}

Notes
-----
- Axis-first strategy: move on the axis with *smaller* |delta| first, stop, then the other axis.
- This node is intentionally simple and avoids global planners for tight spaces.
- If a /grid or /pd arrives while busy, the command is ignored (sender should wait on /state_check == IDLE).
- Safety: sends zero twist when finishing or on exceptions.
"""
import math
import threading
import time
from typing import Dict, Any, Optional

import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
from rclpy.time import Time

from std_msgs.msg import String
from geometry_msgs.msg import Twist

from tf2_ros import Buffer, TransformListener
#from tf_transformations import euler_from_quaternion

# Optional imports for PCA9685 servo (hardware may not exist on dev PCs)
try:
    from adafruit_extended_bus import ExtendedI2C as I2C
    from adafruit_pca9685 import PCA9685
    from adafruit_motor import servo as adafruit_servo
    _HAVE_SERVO = True
except Exception:
    _HAVE_SERVO = False

def yaw_from_quat(qx, qy, qz, qw):
    return math.atan2(2.0*(qw*qz + qx*qy), 1.0 - 2.0*(qy*qy + qz*qz))

class Lift:
    def __init__(self, node: Node):
        self.node = node
        self.enabled = _HAVE_SERVO
        self.angle = 0.0  # remembered last set
        if self.enabled:
            bus = node.declare_parameter('lift.bus', 1).get_parameter_value().integer_value
            addr = node.declare_parameter('lift.addr', 0x60).get_parameter_value().integer_value
            freq = node.declare_parameter('lift.freq', 50).get_parameter_value().integer_value
            channel = node.declare_parameter('lift.channel', 0).get_parameter_value().integer_value
            min_us = node.declare_parameter('lift.min_us', 1000.0).get_parameter_value().double_value
            max_us = node.declare_parameter('lift.max_us', 2000.0).get_parameter_value().double_value
            try:
                i2c = I2C(bus)
                self.pca = PCA9685(i2c, address=addr)
                self.pca.frequency = freq
                self.servo = adafruit_servo.Servo(self.pca.channels[channel], min_pulse=min_us, max_pulse=max_us)
                node.get_logger().info(f"Lift ready on I2C bus={bus} addr=0x{addr:02X} ch={channel} freq={freq}Hz")
            except Exception as e:
                node.get_logger().error(f"Lift init failed: {e}. Running in disabled mode.")
                self.enabled = False
        else:
            node.get_logger().warn("adafruit_* libs not found; Lift disabled (simulation only).")

        self.step_deg = node.declare_parameter('lift.step_deg', 3.0).get_parameter_value().double_value
        self.step_delay = node.declare_parameter('lift.step_delay', 0.02).get_parameter_value().double_value
        self.lock = threading.Lock()

    def move_to(self, target_deg: float):
        target_deg = max(0.0, min(180.0, float(target_deg)))
        with self.lock:
            cur = self.angle
            step = self.step_deg if target_deg >= cur else -self.step_deg
            try:
                if self.enabled:
                    a = cur
                    while (a - target_deg) * step < 0:  # haven't reached
                        a += step
                        self.servo.angle = max(0.0, min(180.0, a))
                        time.sleep(self.step_delay)
                    self.servo.angle = target_deg
                # remember last even in disabled mode
                self.angle = target_deg
            except Exception as e:
                self.node.get_logger().error(f"Lift move_to({target_deg}) failed: {e}")

    def pickup(self):  # up = 180°
        self.move_to(180.0)

    def drop(self):    # down = 0°
        self.move_to(0.0)


class TaskCoordinator(Node):
    def __init__(self):
        super().__init__('task_coordinator')

        # --- Parameters ---
        self.map_frame = self.declare_parameter('tf_map_frame', 'map').get_parameter_value().string_value
        self.base_frame = self.declare_parameter('tf_base_frame', 'base_link').get_parameter_value().string_value
        self.cmd_vel_topic = self.declare_parameter('cmd_vel_topic', '/cmd_vel').get_parameter_value().string_value
        self.rate_hz = float(self.declare_parameter('move_rate_hz', 20.0).get_parameter_value().double_value)
        self.tol = float(self.declare_parameter('tol_m', 0.04).get_parameter_value().double_value)
        self.vmax_x = float(self.declare_parameter('vmax_xy.x', 0.25).get_parameter_value().double_value)
        self.vmax_y = float(self.declare_parameter('vmax_xy.y', 0.25).get_parameter_value().double_value)
        self.kp_x = float(self.declare_parameter('kp_xy.x', 1.2).get_parameter_value().double_value)
        self.kp_y = float(self.declare_parameter('kp_xy.y', 1.2).get_parameter_value().double_value)
        # Added safety/robustness parameters
        self.settle_cycles = int(self.declare_parameter('settle_cycles', 5).get_parameter_value().integer_value)
        self.min_progress = float(self.declare_parameter('min_progress', 0.001).get_parameter_value().double_value)  # [m] per cycle
        self.stall_cycles_max = int(self.declare_parameter('stall_cycles_max', 60).get_parameter_value().integer_value)  # cycles
        self.deadband_x = float(self.declare_parameter('deadband_xy.x', 0.0).get_parameter_value().double_value)
        self.deadband_y = float(self.declare_parameter('deadband_xy.y', 0.02).get_parameter_value().double_value)


        # Grid map: from YAML if given, else built-in example
        self.grid: Dict[str, Dict[str, float]] = {}
        yaml_path = self.declare_parameter('grid_map_yaml', '').get_parameter_value().string_value
        if yaml_path:
            try:
                import yaml
                with open(yaml_path, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    self.grid = data.get('grid_points', {}) or {}
                    self.get_logger().info(f"Loaded {len(self.grid)} grid points from {yaml_path}")
            except Exception as e:
                self.get_logger().error(f"Failed to load grid_map_yaml: {e}")
        if not self.grid:
                    # Fallback disabled: provide grid via grid_map_yaml parameter
                    self.grid = {}
                    self.get_logger().warn("No grid loaded from YAML; grid is empty. Set 'grid_map_yaml' to a valid file.")
        self.tf_buffer = Buffer(cache_time=Duration(seconds=10))
        self.tf_listener = TransformListener(self.tf_buffer, self, spin_thread=True)
        self.cmd_pub = self.create_publisher(Twist, self.cmd_vel_topic, 10)
        self.state_pub = self.create_publisher(String, '/state_check', 10)

        self.create_subscription(String, '/grid', self.on_grid, 10)
        self.create_subscription(String, '/pd', self.on_pd, 10)

        self._busy_lock = threading.Lock()
        self._busy = False

        self.lift = Lift(self)

        self.publish_state("IDLE")
        self.get_logger().info("TaskCoordinator ready. Waiting for /grid or /pd commands…")

    # ----------------- Helpers -----------------
    def publish_state(self, st: str):
        msg = String(); msg.data = st
        self.state_pub.publish(msg)

    def set_busy(self, flag: bool, label: str):
        with self._busy_lock:
            self._busy = flag
        self.publish_state(label if flag else "DONE")
        if not flag:
            # small idle heartbeat after DONE
            self.publish_state("IDLE")

    def get_pose_xy(self) -> Optional[tuple]:
        try:
            tf = self.tf_buffer.lookup_transform(self.map_frame, self.base_frame, Time())
            x = tf.transform.translation.x
            y = tf.transform.translation.y
            q = tf.transform.rotation
            yaw = yaw_from_quat(q.x, q.y, q.z, q.w)
            return (x, y, yaw)
        except Exception as e:
            self.get_logger().warn(f"TF lookup failed: {e}")
            return None

    def stop(self):
        self.cmd_pub.publish(Twist())

    # ----------------- Movement -----------------
    def move_axis_first(self, target_xy: tuple):
            period = 1.0 / max(1e-6, self.rate_hz)
            done_x = done_y = False
            settle_x = settle_y = 0
            prev_dx = prev_dy = None
            stall_cnt_x = stall_cnt_y = 0

            while rclpy.ok() and not (done_x and done_y):
                pose = self.get_pose_xy()
                if pose is None:
                    time.sleep(period)
                    continue

                x, y, _ = pose
                dx = target_xy[0] - x
                dy = target_xy[1] - y

                # Progress (stall) detection
                if prev_dx is not None:
                    stall_cnt_x = stall_cnt_x + 1 if (abs(prev_dx) - abs(dx)) < self.min_progress else 0
                if prev_dy is not None:
                    stall_cnt_y = stall_cnt_y + 1 if (abs(prev_dy) - abs(dy)) < self.min_progress else 0
                prev_dx, prev_dy = dx, dy

                # Decide which axis to move now (keep original policy)
                move_x_first = abs(dx) <= abs(dy)

                tw = Twist()

                # X axis
                if not done_x and (move_x_first or done_y):
                    if abs(dx) <= self.tol:
                        settle_x += 1
                        tw.linear.x = 0.0
                        # Consider done if stable for N cycles, or stalled near target
                        if settle_x >= self.settle_cycles or (stall_cnt_x >= self.stall_cycles_max and abs(dx) <= self.tol * 3.0):
                            done_x = True
                    else:
                        settle_x = 0
                        # Deadband to avoid tiny oscillations
                        if abs(dx) < self.deadband_x:
                            tw.linear.x = 0.0
                        else:
                            vx = max(-self.vmax_x, min(self.vmax_x, self.kp_x * dx))
                            tw.linear.x = vx
                        tw.linear.y = 0.0
                        self.publish_state("MOVING_X")

                # Y axis
                elif not done_y:
                    if abs(dy) <= self.tol:
                        settle_y += 1
                        tw.linear.y = 0.0
                        if settle_y >= self.settle_cycles or (stall_cnt_y >= self.stall_cycles_max and abs(dy) <= self.tol * 3.0):
                            done_y = True
                    else:
                        settle_y = 0
                        if abs(dy) < self.deadband_y:
                            tw.linear.y = 0.0
                        else:
                            vy = max(-self.vmax_y, min(self.vmax_y, self.kp_y * dy))
                            tw.linear.y = vy
                        tw.linear.x = 0.0
                        self.publish_state("MOVING_Y")

                self.cmd_pub.publish(tw)
                time.sleep(period)

            # Ensure stop at the end
            self.stop()
    # ----------------- Callbacks -----------------
    def on_grid(self, msg: String):
        key = msg.data.strip()
        if not key:
            return
        with self._busy_lock:
            if self._busy:
                self.get_logger().warn(f"Busy; ignoring /grid {key}")
                return
            self._busy = True
        try:
            pt = self.grid.get(key)
            if not pt:
                self.get_logger().error(f"/grid key '{key}' not found in grid map")
                self.set_busy(False, "DONE")
                return
            target = (float(pt['x']), float(pt['y']))
            self.get_logger().info(f"Moving to grid {key} → {target}")
            self.move_axis_first(target)
            self.set_busy(False, "DONE")
        except Exception as e:
            self.get_logger().error(f"Move to grid {key} failed: {e}")
            self.stop()
            self.set_busy(False, "DONE")

    def on_pd(self, msg: String):
        cmd = msg.data.strip().lower()
        if cmd not in ("pickup", "drop"):
            self.get_logger().warn(f"Unknown /pd '{cmd}', expected 'pickup' or 'drop'")
            return
        with self._busy_lock:
            if self._busy:
                self.get_logger().warn(f"Busy; ignoring /pd {cmd}")
                return
            self._busy = True
        try:
            if cmd == "pickup":
                self.publish_state("PICKUP")
                self.lift.pickup()
            else:
                self.publish_state("DROP")
                self.lift.drop()
            self.set_busy(False, "DONE")
        except Exception as e:
            self.get_logger().error(f"Lift {cmd} failed: {e}")
            self.set_busy(False, "DONE")


def main():
    rclpy.init()
    node = TaskCoordinator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

