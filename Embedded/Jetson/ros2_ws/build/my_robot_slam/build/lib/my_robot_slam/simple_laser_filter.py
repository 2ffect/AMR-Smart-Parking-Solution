import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
import math # 수학 계산을 위해 math 라이브러리 추가

# 원하는 각도 범위를 여기에 설정 (단위: 도)
# 예: -90도부터 +90도까지만 사용 (로봇의 전방 180도)
MIN_PLUS_ANGLE_DEGREES = 30.0
MAX_PLUS_ANGLE_DEGREES = 180.0
MIN_MINUS_ANGLE_DEGREES = -180.0
MAX_MINUS_ANGLE_DEGREES = 0.0

class SimpleLaserFilter(Node):
    def __init__(self):
        super().__init__('simple_angle_filter')
        
        # 라디안으로 변환
        self.min_plus_angle_rad = math.radians(MIN_PLUS_ANGLE_DEGREES)
        self.max_plus_angle_rad = math.radians(MAX_PLUS_ANGLE_DEGREES)
        self.min_minus_angle_rad = math.radians(MIN_MINUS_ANGLE_DEGREES)
        self.max_minus_angle_rad = math.radians(MAX_MINUS_ANGLE_DEGREES)

        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile=qos_profile_sensor_data)
        
        self.publisher = self.create_publisher(LaserScan, '/scan_filtered', 10)
        self.get_logger().info("Simple Angle Filter started. Applying custom angle ranges.")


    def scan_callback(self, msg):
        filtered_msg = msg
        new_ranges = []
        
        # 각 포인트의 각도를 계산하기 위해 enumerate 사용
        for i, r in enumerate(msg.ranges):
            # 현재 포인트의 각도 계산
            current_angle = msg.angle_min + i * msg.angle_increment

            # 원하는 각도 범위 안에 있는지 확인
            if self.min_plus_angle_rad <= current_angle <= self.max_plus_angle_rad:
                # 범위 안이면 원래 값 유지
                new_ranges.append(r)
            elif self.min_minus_angle_rad <= current_angle <= self.max_minus_angle_rad:
                new_ranges.append(r)
            else:
                # 범위 밖이면 무한대(inf) 값으로 변경하여 제거
                new_ranges.append(float('inf'))

        filtered_msg.ranges = new_ranges
        self.publisher.publish(filtered_msg)

def main(args=None):
    rclpy.init(args=args)
    simple_filter_node = SimpleLaserFilter()
    rclpy.spin(simple_filter_node) 
    simple_filter_node.destroy_node() 
    rclpy.shutdown()

if __name__ == '__main__':
    main()
