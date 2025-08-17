import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
import math

# --- 필터링을 위한 파라미터 ---
# 이 거리보다 가까운 모든 포인트는 무시됩니다. (단위: 미터)
# RViz에서 로봇 기둥까지의 거리를 측정한 후, 그 값보다 약간 크게 설정하는 것이 좋습니다.
IGNORE_RANGE_LESS_THAN_METERS = 0.18 # 예시: 18cm

class SimpleDistanceFilter(Node):
    def __init__(self):
        super().__init__('simple_distance_filter')
        
        self.ignore_range_m = IGNORE_RANGE_LESS_THAN_METERS

        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile=qos_profile_sensor_data)
        
        self.publisher = self.create_publisher(LaserScan, '/scan_filtered', 10)
        self.get_logger().info(f"Simple Distance Filter started. Ignoring ranges less than {self.ignore_range_m}m.")

    def scan_callback(self, msg):
        # new_ranges = list(msg.ranges) # 원본을 수정하지 않으려면 리스트로 복사
        new_ranges = []

        for r in msg.ranges:
            # 조건: 현재 포인트의 거리가 설정된 무시 거리보다 가까운가?
            if r < self.ignore_range_m:
                new_ranges.append(float('inf')) # 가깝다면 무한대(inf) 값으로 변경하여 제거
            else:
                new_ranges.append(r) # 그렇지 않다면 원래 값 유지

        msg.ranges = new_ranges
        self.publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    simple_filter_node = SimpleDistanceFilter()
    rclpy.spin(simple_filter_node) 
    simple_filter_node.destroy_node() 
    rclpy.shutdown()

if __name__ == '__main__':
    main()
