#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROS2 Mecanum Controller (Per-Wheel PID for Translation + Open-Loop Spin)
- Sub: /imu/data (sensor_msgs/Imu)
- Sub: /cmd_vel   (geometry_msgs/Twist)  # latch: first non-zero runs until zero arrives
- Pub: /heading_hold_state (std_msgs/String) [optional status: IDLE / BUSY:<mode>]

Modes (chosen by dominant component):
- forward/backward : from linear.x    (base_duty_fwd, yaw PID hold)
- left/right       : from linear.y    (base_duty_lat, yaw PID hold)
- spin_left/right  : from angular.z   (base_duty_rot, OPEN-LOOP spin)

Run:
  sudo systemctl enable --now pigpiod   # or: sudo pigpiod
  python3 mecanum_heading_hold_ros_pw_rot.py

Examples:
  # forward (latched)
  ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.3}}' -1
  # spin CCW (latched)
  ros2 topic pub /cmd_vel geometry_msgs/Twist '{angular: {z: 0.6}}' -1
  # stop
  ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}' -1
"""

import math
import threading
import time
from dataclasses import dataclass
from typing import Optional

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from sensor_msgs.msg import Imu
from geometry_msgs.msg import Twist
from std_msgs.msg import String

try:
    import pigpio  # type: ignore
except Exception:
    raise RuntimeError("pigpio is required. Install & run daemon: sudo apt-get install pigpio && sudo systemctl enable --now pigpiod")

# ---------------- Defaults (overridable via ROS params) ----------------
BASE_DUTY_FWD = 40.0   # forward/backward translation
BASE_DUTY_LAT = 50.0   # left/right translation
BASE_DUTY_ROT = 45.0   # in-place rotation (open-loop)

CONTROL_HZ   = 50.0
PWM_FREQ_HZ  = 5000
RAMP_UP_MS   = 300
RAMP_DOWN_MS = 300
BRAKE_ON_STOP = True

# GPIO pins (BCM) — edit to your wiring
LF_EN, LF_IN1, LF_IN2 = 13, 20, 21
RF_EN, RF_IN1, RF_IN2 = 12, 5, 6
LB_EN, LB_IN1, LB_IN2 = 19, 22, 23
RB_EN, RB_IN1, RB_IN2 = 18, 17, 27

# Per-wheel PID defaults (translation)
PER_WHEEL = {
    "LF": dict(kp=70.0, ki=3.0, kd=6.0, delta_max=30.0, scale=1.00, bias=0.0),
    "RF": dict(kp=70.0, ki=3.0, kd=6.0, delta_max=30.0, scale=1.00, bias=0.0),
    "LB": dict(kp=70.0, ki=3.0, kd=6.0, delta_max=30.0, scale=1.00, bias=0.0),
    "RB": dict(kp=70.0, ki=3.0, kd=6.0, delta_max=30.0, scale=1.00, bias=0.0),
}
YAW_CORR_SIGN = 1.0     # flip to -1.0 if correction pushes wrong way

# ----------------------------------------------------------------------

@dataclass
class MotorPins:
    en: int; in1: int; in2: int

def clamp(v, lo, hi): return lo if v < lo else hi if v > hi else v
def duty255(pct: float) -> int:
    pct = clamp(pct, 0.0, 100.0)
    return int(round(pct * 255.0 / 100.0))

def quat_to_yaw(qx, qy, qz, qw) -> float:
    """Yaw [rad] from REP-103 quaternion (ENU)."""
    siny_cosp = 2.0 * (qw*qz + qx*qy)
    cosy_cosp = 1.0 - 2.0 * (qy*qy + qz*qz)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    if yaw > math.pi: yaw -= 2*math.pi
    if yaw < -math.pi: yaw += 2*math.pi
    return yaw

class PID:
    def __init__(self, kp, ki, kd, delta_max):
        self.kp=kp; self.ki=ki; self.kd=kd
        self.delta_max=abs(delta_max)
        self.ei=0.0; self.e_last=0.0; self.t_last=None
    def reset(self):
        self.ei=0.0; self.e_last=0.0; self.t_last=None
    def update(self, e: float, dt_def: float) -> float:
        t=time.time()
        dt=(t-self.t_last) if self.t_last else dt_def
        self.t_last=t
        self.ei += e*dt
        ed=(e-self.e_last)/max(1e-6,dt)
        self.e_last=e
        u=self.kp*e + self.ki*self.ei + self.kd*ed
        return clamp(u, -self.delta_max, self.delta_max)

class MecanumPWRot(Node):
    def __init__(self):
        super().__init__('mecanum_heading_hold_pw_rot')

        # Parameters
        self.declare_parameter('base_duty_fwd', BASE_DUTY_FWD)
        self.declare_parameter('base_duty_lat', BASE_DUTY_LAT)
        self.declare_parameter('base_duty_rot', BASE_DUTY_ROT)
        self.declare_parameter('control_hz', CONTROL_HZ)
        self.declare_parameter('pwm_freq_hz', PWM_FREQ_HZ)
        self.declare_parameter('ramp_up_ms', RAMP_UP_MS)
        self.declare_parameter('ramp_down_ms', RAMP_DOWN_MS)
        self.declare_parameter('brake_on_stop', BRAKE_ON_STOP)
        self.declare_parameter('yaw_corr_sign', YAW_CORR_SIGN)

        # Per-wheel params
        for w, d in PER_WHEEL.items():
            self.declare_parameter(f'{w.lower()}_kp', d['kp'])
            self.declare_parameter(f'{w.lower()}_ki', d['ki'])
            self.declare_parameter(f'{w.lower()}_kd', d['kd'])
            self.declare_parameter(f'{w.lower()}_delta_max', d['delta_max'])
            self.declare_parameter(f'{w.lower()}_scale', d['scale'])
            self.declare_parameter(f'{w.lower()}_bias', d['bias'])

        # Pins
        self.declare_parameter('lf_en', LF_EN); self.declare_parameter('lf_in1', LF_IN1); self.declare_parameter('lf_in2', LF_IN2)
        self.declare_parameter('rf_en', RF_EN); self.declare_parameter('rf_in1', RF_IN1); self.declare_parameter('rf_in2', RF_IN2)
        self.declare_parameter('lb_en', LB_EN); self.declare_parameter('lb_in1', LB_IN1); self.declare_parameter('lb_in2', LB_IN2)
        self.declare_parameter('rb_en', RB_EN); self.declare_parameter('rb_in1', RB_IN1); self.declare_parameter('rb_in2', RB_IN2)

        # Load parameters
        gp=self.get_parameter
        self.base_duty_fwd=float(gp('base_duty_fwd').value)
        self.base_duty_lat=float(gp('base_duty_lat').value)
        self.base_duty_rot=float(gp('base_duty_rot').value)
        self.control_hz=float(gp('control_hz').value); self.period = 1.0/max(1e-3,self.control_hz)
        self.pwm_freq_hz=int(gp('pwm_freq_hz').value)
        self.ramp_up_ms=int(gp('ramp_up_ms').value)
        self.ramp_down_ms=int(gp('ramp_down_ms').value)
        self.brake_on_stop=bool(gp('brake_on_stop').value)
        self.corr_sign=float(gp('yaw_corr_sign').value)

        # pigpio
        self.mot_pins={
            "LF": MotorPins(int(gp('lf_en').value), int(gp('lf_in1').value), int(gp('lf_in2').value)),
            "RF": MotorPins(int(gp('rf_en').value), int(gp('rf_in1').value), int(gp('rf_in2').value)),
            "LB": MotorPins(int(gp('lb_en').value), int(gp('lb_in1').value), int(gp('lb_in2').value)),
            "RB": MotorPins(int(gp('rb_en').value), int(gp('rb_in1').value), int(gp('rb_in2').value)),
        }
        self.pi = pigpio.pi()
        if not self.pi.connected:
            raise RuntimeError("Failed to connect pigpio. sudo systemctl enable --now pigpiod")
        for m in self.mot_pins.values():
            self.pi.set_mode(m.en, pigpio.OUTPUT)
            self.pi.set_mode(m.in1, pigpio.OUTPUT)
            self.pi.set_mode(m.in2, pigpio.OUTPUT)
            self.pi.set_PWM_frequency(m.en, self.pwm_freq_hz)
            self.pi.set_PWM_dutycycle(m.en, 0)
            self.pi.write(m.in1, 0); self.pi.write(m.in2, 0)

        # Per-wheel PID
        self.pid={}; self.scale={}; self.bias={}; self.dmax={}
        for w in ("LF","RF","LB","RB"):
            kp=float(gp(f'{w.lower()}_kp').value)
            ki=float(gp(f'{w.lower()}_ki').value)
            kd=float(gp(f'{w.lower()}_kd').value)
            dm=float(gp(f'{w.lower()}_delta_max').value); self.dmax[w]=dm
            self.pid[w]=PID(kp,ki,kd,dm)
            self.scale[w]=float(gp(f'{w.lower()}_scale').value)
            self.bias[w]=float(gp(f'{w.lower()}_bias').value)

        # State
        self.yaw_now=0.0
        self.yaw_ref: Optional[float] = None
        self.busy=False
        self.mode: Optional[str] = None
        self.base_target=0.0
        self.state_pub = self.create_publisher(String, '/heading_hold_state', 10)

        # ROS I/O
        self.create_subscription(Imu, '/imu/data', self.imu_cb, qos_profile_sensor_data)
        self.create_subscription(Twist, '/cmd_vel', self.cmd_cb, 10)

        # Worker
        self._stop_ev = threading.Event()
        self._th = threading.Thread(target=self.control_loop, daemon=True); self._th.start()

        self.get_logger().info("mecanum_heading_hold_pw_rot started. Non-zero /cmd_vel starts; zero stops.")

    # ------------- Callbacks -------------
    def imu_cb(self, msg: Imu):
        self.yaw_now = quat_to_yaw(msg.orientation.x, msg.orientation.y, msg.orientation.z, msg.orientation.w)

    def cmd_cb(self, msg: Twist):
        nz = (abs(msg.linear.x)+abs(msg.linear.y)+abs(msg.angular.z)) > 1e-6
        if not nz:
            self.busy=False; self.mode=None; self.base_target=0.0
            self.stop_all(); self.state_pub.publish(String(data="IDLE")); return
        if self.busy:  # latch behavior
            return

        ax=abs(msg.linear.x); ay=abs(msg.linear.y); az=abs(msg.angular.z)
        if az >= ax and az >= ay and az > 1e-6:
            self.mode = 'spin_left' if msg.angular.z > 0.0 else 'spin_right'
            self.base_target = self.base_duty_rot
        elif ax >= ay:
            self.mode = 'forward' if msg.linear.x >= 0.0 else 'backward'
            self.base_target = self.base_duty_fwd
        else:
            self.mode = 'left' if msg.linear.y > 0.0 else 'right'
            self.base_target = self.base_duty_lat

        # lock heading for translation modes
        self.yaw_ref = self.yaw_now
        for c in self.pid.values(): c.reset()
        self.busy=True; self.state_pub.publish(String(data=f"BUSY:{self.mode}"))

    # ------------- Low-level IO -------------
    def set_pwm(self, m: MotorPins, duty_pct: float, forward: bool):
        d = duty255(abs(duty_pct)); self.pi.set_PWM_dutycycle(m.en, d)
        if d == 0:
            if BRAKE_ON_STOP: self.pi.write(m.in1,1); self.pi.write(m.in2,1)
            else:             self.pi.write(m.in1,0); self.pi.write(m.in2,0)
            return
        if forward: self.pi.write(m.in1,1); self.pi.write(m.in2,0)
        else:       self.pi.write(m.in1,0); self.pi.write(m.in2,1)

    def stop_all(self):
        for m in self.mot_pins.values(): self.set_pwm(m, 0.0, True)

    # ------------- Main control loop -------------
    def control_loop(self):
        yaw_sign = {
            'forward': {'LF': -1, 'LB': -1, 'RF': +1, 'RB': +1},
            'backward':{'LF': +1, 'LB': +1, 'RF': -1, 'RB': -1},
            'left':    {'LF': +1, 'LB': -1, 'RF': +1, 'RB': -1},
            'right':   {'LF': -1, 'LB': +1, 'RF': -1, 'RB': +1},
            'spin_left':  {'LF': 0, 'LB': 0, 'RF': 0, 'RB': 0},
            'spin_right': {'LF': 0, 'LB': 0, 'RF': 0, 'RB': 0},
        }
        base_dir = {
            'forward': {'LF': True,  'LB': True,  'RF': True,  'RB': True},
            'backward':{'LF': False, 'LB': False, 'RF': False, 'RB': False},
            'left':    {'LF': False, 'LB': True,  'RF': True,  'RB': False},  # strafe left
            'right':   {'LF': True,  'LB': False, 'RF': False, 'RB': True},   # strafe right
            'spin_left':  {'LF': False, 'LB': False, 'RF': True,  'RB': True },  # CCW
            'spin_right': {'LF': True,  'LB': True,  'RF': False, 'RB': False},  # CW
        }

        # ramp helper
        def ramp_to(target, ms):
            steps = max(1, int(ms/20))
            for i in range(1, steps+1):
                yield target * (i/steps)

        while not self._stop_ev.is_set():
            if not self.busy or self.mode is None:
                time.sleep(self.period); continue

            mode=self.mode; base=self.base_target

            # SPIN: open-loop (no yaw PID)
            if mode in ('spin_left','spin_right'):
                if getattr(self,'_spin_first',True):
                    for b in ramp_to(base,self.ramp_up_ms):
                        for w in ("LF","LB","RF","RB"):
                            b_w = clamp(b*self.scale[w] + self.bias[w], 0.0, 100.0)
                            self.set_pwm(self.mot_pins[w], b_w, base_dir[mode][w])
                        time.sleep(self.period)
                    self._spin_first=False
                else:
                    for w in ("LF","LB","RF","RB"):
                        b_w = clamp(base*self.scale[w] + self.bias[w], 0.0, 100.0)
                        self.set_pwm(self.mot_pins[w], b_w, base_dir[mode][w])
                time.sleep(self.period)
                continue
            else:
                self._spin_first=True  # leaving spin

            # TRANSLATION: per-wheel PID heading hold
            # base per wheel
            base_w = {w: clamp(base*self.scale[w] + self.bias[w], 0.0, 100.0) for w in ("LF","RF","LB","RB")}

            # yaw error
            e = self.yaw_ref - self.yaw_now
            while e > math.pi: e -= 2*math.pi
            while e < -math.pi: e += 2*math.pi
            e *= self.corr_sign

            # each wheel PID
            delta = {w: self.pid[w].update(e, self.period) for w in ("LF","RF","LB","RB")}

            # compose and command
            for w in ("LF","LB","RF","RB"):
                duty = clamp(base_w[w] + yaw_sign[mode][w] * delta[w], 0.0, 100.0)
                self.set_pwm(self.mot_pins[w], duty, base_dir[mode][w])

            time.sleep(self.period)

        self.stop_all()

    # ------------- Shutdown -------------
    def destroy_node(self):
        self._stop_ev.set()
        try:
            if hasattr(self,'_th'): self._th.join(timeout=1.0)
        except Exception: pass
        try:
            self.stop_all(); self.pi.stop()
        except Exception: pass
        super().destroy_node()

def main():
    rclpy.init()
    node = MecanumPWRot()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()

