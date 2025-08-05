#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import time
import math
import numpy as np
from mpu9250_jmdev.registers import *
from mpu9250_jmdev.mpu_9250 import MPU9250
from ahrs.filters import Madgwick
from ahrs.common.orientation import q2R
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from tf2_ros import TransformBroadcaster

# ─── 필터 클래스 (기존 코드와 동일) ──────────────────────────────────
class LowPassFilter:
    # ... (기존 코드 붙여넣기) ...
class KalmanFilter1D:
    # ... (기존 코드 붙여넣기) ...
class KalmanFilter3D:
    # ... (기존 코드 붙여넣기) ...

# ─── ROS2 노드 클래스 ───────────────────────────────────────────────
class InertialNavNode(Node):
    def __init__(self):
        super().__init__('imu_sensor_node')

        # 파라미터 선언
        self.declare_parameters(
            namespace='',
            parameters=[
                ('cal_samples', 500),
                ('cal_delay', 0.005),
                ('lpf_alpha', 0.3),
                ('kf_q', 0.005),
                ('kf_r', 0.05),
                ('madgwick_beta', 0.1),
                ('zupt_thresh_g', 0.05),
                ('vel_thresh_ms', 0.02),
                ('dt_target', 0.01),
                ('odom_frame_id', 'odom'),
                ('base_frame_id', 'base_link')
            ])

        # 파라미터 가져오기
        self.dt = self.get_parameter('dt_target').value
        self.odom_frame_id = self.get_parameter('odom_frame_id').value
        self.base_frame_id = self.get_parameter('base_frame_id').value

        # MPU 초기화
        self.mpu = MPU9250(address_ak=AK8963_ADDRESS, address_mpu_master=MPU9050_ADDRESS_68,
                           bus=1, gfs=GFS_250, afs=AFS_2G, mfs=AK8963_BIT_16, mode=AK8963_MODE_C100HZ)
        self.mpu.configure()
        time.sleep(0.1)

        # 캘리브레이션
        self.gyro_bias, self.accel_bias = self.calibrate_sensors()

        # 필터 및 AHRS 초기화
        self.lpf_acc = LowPassFilter(self.get_parameter('lpf_alpha').value)
        self.kf_acc = KalmanFilter3D(self.get_parameter('kf_q').value, self.get_parameter('kf_r').value)
        self.madgwick = Madgwick(sampleperiod=self.dt, beta=self.get_parameter('madgwick_beta').value)

        # 상태 변수 초기화
        self.q = np.array([1.0, 0.0, 0.0, 0.0])
        self.pos = np.array([0.0, 0.0, 0.0])
        self.vel = np.array([0.0, 0.0, 0.0])
        
        # Publisher 및 TF Broadcaster 초기화
        self.odom_pub = self.create_publisher(Odometry, 'odom', 10)
        self.tf_broadcaster = TransformBroadcaster(self)

        # 메인 루프를 위한 타이머 생성
        self.timer = self.create_timer(self.dt, self.timer_callback)
        self.get_logger().info("Inertial navigation node has been started.")

    def calibrate_sensors(self):
        cal_samples = self.get_parameter('cal_samples').value
        cal_delay = self.get_parameter('cal_delay').value
        self.get_logger().info("Calibration: Keep device stationary...")
        time.sleep(1)
        # ... (기존 캘리브레이션 로직 복사, logger -> self.get_logger()) ...
        gx_b = gy_b = gz_b = 0.0
        ax_b = ay_b = az_b = 0.0
        for _ in range(cal_samples):
            ax, ay, az = self.mpu.readAccelerometerMaster()
            gx, gy, gz = self.mpu.readGyroscopeMaster()
            ax_b += ax; ay_b += ay; az_b += az
            gx_b += gx; gy_b += gy; gz_b += gz
            time.sleep(cal_delay)
        gx_b /= cal_samples; gy_b /= cal_samples; gz_b /= cal_samples
        ax_b /= cal_samples; ay_b /= cal_samples; az_b /= cal_samples
        az_b -= 1.0
        self.get_logger().info(f"gyro_bias = ({gx_b:.6f}, {gy_b:.6f}, {gz_b:.6f}) °/s")
        self.get_logger().info(f"accel_bias = ({ax_b:.6f}, {ay_b:.6f}, {az_b:.6f}) g")
        return (gx_b, gy_b, gz_b), (ax_b, ay_b, az_b)

    def timer_callback(self):
        # 센서 읽기
        ax, ay, az = self.mpu.readAccelerometerMaster()
        gx, gy, gz = self.mpu.readGyroscopeMaster()
        mx, my, mz = self.mpu.readMagnetometerMaster()

        # bias 제거
        ax -= self.accel_bias[0]; ay -= self.accel_bias[1]; az -= self.accel_bias[2]
        gx -= self.gyro_bias[0]; gy -= self.gyro_bias[1]; gz -= self.gyro_bias[2]

        # 가속도 필터링
        acc_lpf = self.lpf_acc.filter([ax,ay,az])
        acc = self.kf_acc.filter(acc_lpf)

        # 자세 추정
        gyr = np.radians([gx,gy,gz])
        mag = np.array([mx,my,mz])
        self.q = self.madgwick.updateMARG(self.q, gyr=gyr, acc=acc, mag=mag)
        
        # 중력 제거
        R_be = q2R(self.q).T
        lin_body = acc - q2R(self.q).dot([0, 0, 1.0])
        lin_earth = R_be.dot(lin_body) * 9.81

        # ZUPT
        zupt_thresh_g = self.get_parameter('zupt_thresh_g').value
        vel_thresh_ms = self.get_parameter('vel_thresh_ms').value
        
        is_stationary = np.linalg.norm(lin_body) < zupt_thresh_g
        if is_stationary:
            self.vel = np.array([0.0, 0.0, 0.0])
        else:
            self.vel += lin_earth * self.dt
        
        # 속도 기반 추가 ZUPT
        if np.linalg.norm(self.vel) < vel_thresh_ms:
             self.vel = np.array([0.0, 0.0, 0.0])

        # 위치 적분
        self.pos += self.vel * self.dt

        # Odometry 메시지 발행
        odom_msg = Odometry()
        odom_msg.header.stamp = self.get_clock().now().to_msg()
        odom_msg.header.frame_id = self.odom_frame_id
        odom_msg.child_frame_id = self.base_frame_id
        
        odom_msg.pose.pose.position.x = self.pos[0]
        odom_msg.pose.pose.position.y = self.pos[1]
        odom_msg.pose.pose.position.z = self.pos[2] # 3D 위치
        odom_msg.pose.pose.orientation.w = self.q[0]
        odom_msg.pose.pose.orientation.x = self.q[1]
        odom_msg.pose.pose.orientation.y = self.q[2]
        odom_msg.pose.pose.orientation.z = self.q[3]

        odom_msg.twist.twist.linear.x = self.vel[0]
        odom_msg.twist.twist.linear.y = self.vel[1]
        odom_msg.twist.twist.linear.z = self.vel[2]

        self.odom_pub.publish(odom_msg)

        # TF 발행
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = self.odom_frame_id
        t.child_frame_id = self.base_frame_id
        t.transform.translation.x = self.pos[0]
        t.transform.translation.y = self.pos[1]
        t.transform.translation.z = self.pos[2]
        t.transform.rotation.w = self.q[0]
        t.transform.rotation.x = self.q[1]
        t.transform.rotation.y = self.q[2]
        t.transform.rotation.z = self.q[3]
        self.tf_broadcaster.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = InertialNavNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Keyboard interrupt, shutting down.")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
