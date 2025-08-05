# rc_car_driver_node.py

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# 기존 코드에서 가져온 하드웨어 제어 라이브러리
import board
import busio
from adafruit_pca9685 import PCA9685
from adafruit_servokit import ServoKit

# 기존 PWMThrottleHat 클래스를 그대로 사용
class PWMThrottleHat:
    def __init__(self, pwm, channel):
        self.pwm = pwm
        self.channel = channel
        self.pwm.frequency = 60

    def set_throttle(self, throttle):
        pulse = int(0xFFFF * abs(throttle))
        if throttle < 0: # 후진
            self.pwm.channels[self.channel + 5].duty_cycle = pulse
            self.pwm.channels[self.channel + 4].duty_cycle = 0
            self.pwm.channels[self.channel + 3].duty_cycle = 0xFFFF
        elif throttle > 0: # 전진
            self.pwm.channels[self.channel + 5].duty_cycle = pulse
            self.pwm.channels[self.channel + 4].duty_cycle = 0xFFFF
            self.pwm.channels[self.channel + 3].duty_cycle = 0
        else: # 정지
            self.pwm.channels[self.channel + 5].duty_cycle = 0
            self.pwm.channels[self.channel + 4].duty_cycle = 0
            self.pwm.channels[self.channel + 3].duty_cycle = 0

class RCCarDriverNode(Node):
    def __init__(self):
        super().__init__('rc_car_driver_node')
        
        # --- 하드웨어 초기화 ---
        self.get_logger().info('하드웨어 초기화를 시작합니다...')
        try:
            i2c = busio.I2C(board.SCL, board.SDA)
            pca = PCA9685(i2c)
            pca.frequency = 60

            self.motor_hat = PWMThrottleHat(pca, channel=0)
            self.kit = ServoKit(channels=16, i2c=i2c, address=0x60)
            
            # 조향 서보(0번 채널)와 관련된 설정
            self.steering_servo = self.kit.servo[0]
            self.STEERING_CENTER = 100  # 조향 서보의 중앙값 (기존 코드 값)
            self.STEERING_RANGE = 40    # 조향 서보의 최대 회전 범위 (좌/우)
            self.steering_servo.angle = self.STEERING_CENTER # 중앙으로 초기화

            self.get_logger().info('하드웨어 초기화 완료.')
        except Exception as e:
            self.get_logger().error(f'하드웨어 초기화 실패: {e}')
            raise e

        # --- /cmd_vel 토픽 구독자 생성 ---
        self.subscription = self.create_subscription(
            Twist,
            'cmd_vel',
            self.cmd_vel_callback,
            10)
        self.get_logger().info('RC카 제어 노드가 준비되었습니다. /cmd_vel 토픽을 기다립니다.')

    def cmd_vel_callback(self, msg):
        # 1. Twist 메시지로부터 선속도(linear.x)와 각속도(angular.z) 값을 가져옴
        #    linear.x: 전진/후진 명령. 값의 범위는 보통 -1.0 ~ 1.0
        #    angular.z: 좌/우 회전 명령. 값의 범위는 보통 -1.0 ~ 1.0
        throttle_input = msg.linear.x
        steering_input = msg.angular.z

        # 2. 각속도(steering_input)를 조향 서보의 각도(0~180)로 변환
        #    - angular.z가 양수이면 좌회전, 음수이면 우회전으로 가정 (필요시 부호 반전)
        #    - STEERING_CENTER를 기준으로 STEERING_RANGE 범위 내에서 움직이도록 계산
        steering_angle = self.STEERING_CENTER - (steering_input * self.STEERING_RANGE)
        
        # 서보 각도가 0~180 범위를 벗어나지 않도록 제한
        if steering_angle < 0:
            steering_angle = 0
        elif steering_angle > 180:
            steering_angle = 180
            
        # 3. 선속도(throttle_input)를 모터의 throttle 값(-1.0 ~ 1.0)으로 변환
        #    - 여기서는 입력값을 그대로 사용하지만, 필요에 따라 속도 제한 등을 추가할 수 있음
        throttle_output = throttle_input

        print(steering_angle)
        print(throttle_output)
        # 4. 계산된 값으로 실제 하드웨어 제어
        self.steering_servo.angle = steering_angle
        self.motor_hat.set_throttle(throttle_output)

def main(args=None):
    rclpy.init(args=args)
    try:
        rc_car_driver_node = RCCarDriverNode()
        rclpy.spin(rc_car_driver_node)
    except Exception as e:
        print(f'노드 실행 중 에러 발생: {e}')
    finally:
        rclpy.shutdown()

if __name__ == '__main__':
    main()
