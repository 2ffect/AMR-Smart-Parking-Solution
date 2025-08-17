import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
import tf2_ros
import socketio
import time
import json
import math

class GridBasedPositionReporter(Node):
    def __init__(self):
        super().__init__('grid_based_position_reporter')
        # Socket.IO 클라이언트 객체 생성
        self.sio = socketio.Client()
        
        # 서버 연결/해제 시 로그를 출력할 이벤트 핸들러 등록
        self.sio.on('connect', lambda: self.get_logger().info('Successfully connected to server.'))
        self.sio.on('disconnect', lambda: self.get_logger().warn('Disconnected from server.'))

        # 런치 파일에서 값을 받을 파라미터 선언
        self.declare_parameter('server_url', 'http://localhost:8000')
        self.declare_parameter('grid_size', 1.0)
        
        self.server_url = self.get_parameter('server_url').get_parameter_value().string_value
        self.grid_size = self.get_parameter('grid_size').get_parameter_value().double_value

        # TF 리스너 및 마지막 그리드 좌표를 저장할 변수 초기화
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        self.last_grid_x = None
        self.last_grid_y = None
        
        self.get_logger().info(f"Reporter started. Server URL: {self.server_url}, Grid Size: {self.grid_size}m")

    def run(self):
        # 서버에 연결 시도
        try:
            self.sio.connect(self.server_url)
        except socketio.exceptions.ConnectionError as e:
            self.get_logger().error(f'Failed to connect to server: {e}')
            return

        # 연결된 상태에서 주기적으로 위치 확인 및 전송
        while rclpy.ok() and self.sio.connected:
            rclpy.spin_once(self, timeout_sec=0.1) # ROS 콜백 처리를 위해 필요
            position_data_json = self.get_position_if_changed()
            if position_data_json:
                # 'robot_position_update' 이벤트 이름으로 EC2 서버에 데이터 전송
                self.sio.emit('robot_position_update', position_data_json)
            time.sleep(0.1)

        if self.sio.connected:
            self.sio.disconnect()

    def get_position_if_changed(self):
        try:
            # 'map' 좌표계 기준 'base_link'(로봇)의 위치를 조회
            trans = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time(), timeout=Duration(seconds=0.1))
            x = trans.transform.translation.x
            y = trans.transform.translation.y

            # 현재 좌표를 정수 그리드 좌표로 변환
            current_grid_x = math.floor(x / self.grid_size)
            current_grid_y = math.floor(y / self.grid_size)

            # 마지막으로 보낸 그리드 좌표와 다를 경우에만 데이터 생성
            if self.last_grid_x is None or current_grid_x != self.last_grid_x or current_grid_y != self.last_grid_y:
                self.get_logger().info(f'New grid cell entered: ({current_grid_x}, {current_grid_y})')
                self.last_grid_x = current_grid_x
                self.last_grid_y = current_grid_y
                return json.dumps({'grid_x': current_grid_x, 'grid_y': current_grid_y})
            else:
                return None # 변경 없으면 None 반환
        except tf2_ros.TransformException:
            # TF 정보를 아직 받지 못했을 때 경고 (5초에 한 번만)
            self.get_logger().warn('Could not get transform from map to base_link.', throttle_duration_sec=5.0)
            return None

def main(args=None):
    rclpy.init(args=args)
    node = GridBasedPositionReporter()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
