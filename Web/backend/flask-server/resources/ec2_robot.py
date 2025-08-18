# ec2_robot.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import math, time, threading, queue, argparse
import requests, socketio
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose

# ───────────────────────────── 서보 컨트롤러 ─────────────────────────────
class ServoController:
    """
    PCA9685 + adafruit_motor.servo 사용.
    pick() → close_angle, drop() → open_angle 로 구동.
    라이브러리 미설치/하드웨어 부재면 안전하게 '시뮬레이션' 모드.
    """
    def __init__(self, bus=1, addr=0x40, freq=50, channel=0,
                 min_us=1000.0, max_us=2000.0,
                 open_angle=0.0, close_angle=90.0):
        self.sim = False
        self.open_angle = float(open_angle)
        self.close_angle = float(close_angle)
        try:
            from adafruit_extended_bus import ExtendedI2C as I2C
            from adafruit_pca9685 import PCA9685
            from adafruit_motor import servo as adafruit_servo
            i2c = I2C(int(bus))
            self._pca = PCA9685(i2c, address=int(addr))
            self._pca.frequency = int(freq)
            self._servo = adafruit_servo.Servo(
                self._pca.channels[int(channel)],
                min_pulse=float(min_us), max_pulse=float(max_us)
            )
        except Exception as e:
            print(f"[Servo] 라이브러리/하드웨어 사용 불가 → 시뮬레이션 모드 전환: {e}")
            self.sim = True
            self._pca = None
            self._servo = None

    def set_angle(self, angle):
        angle = max(0.0, min(180.0, float(angle)))
        if self.sim:
            print(f"[Servo][SIM] angle={angle}°")
            return
        self._servo.angle = angle

    def pick(self):
        # 집기(닫기)
        self.set_angle(self.close_angle)
        time.sleep(0.3)

    def drop(self):
        # 내려놓기(열기)
        self.set_angle(self.open_angle)
        time.sleep(0.3)

# ───────────────────────────── 유틸 ─────────────────────────────
def quat_from_yaw(yaw_rad: float):
    return (0.0, 0.0, math.sin(yaw_rad/2.0), math.cos(yaw_rad/2.0))

# ───────────────────────────── 실행기 노드 ─────────────────────────────
class BackendNav2Executor(Node):
    """
    - Socket.IO로 plan(steps 또는 path/approach/exit/return) 수신
    - 각 step을 큐에 넣어 순차 실행
      * pick  : spot( id 또는 spot_code ) 위치로 필요시 이동 → 서보 pick() → /robot/position 보고
      * move  : path( id / spot_code / {x,y} 혼합 가능 )를 한 점씩 Nav2 이동 → 매번 /robot/position 보고
      * drop  : spot( id 또는 spot_code ) 위치로 필요시 이동 → 서보 drop() → /robot/position 보고
    - 좌표 사전은 시작 시 /parking/api/spots에서 받아 캐시(id, spot_code → x,y)
    """
    def __init__(self, server_url: str, map_frame='map',
                 servo_bus=1, servo_addr=0x40, servo_freq=50, servo_channel=0,
                 servo_min_us=1000.0, servo_max_us=2000.0,
                 servo_open_angle=0.0, servo_close_angle=90.0):
        super().__init__('backend_nav2_executor')
        self.server = server_url.rstrip('/')
        self.map_frame = map_frame

        # Nav2
        self.nav = ActionClient(self, NavigateToPose, 'navigate_to_pose')

        # 서보
        self.servo = ServoController(
            bus=servo_bus, addr=servo_addr, freq=servo_freq, channel=servo_channel,
            min_us=servo_min_us, max_us=servo_max_us,
            open_angle=servo_open_angle, close_angle=servo_close_angle
        )

        # spot 맵
        self.spot_by_id = {}      # id -> (x,y,spot_code)
        self.spot_by_code = {}    # code(대문자) -> (x,y,id)
        self._refresh_spotmap()

        # 작업 큐
        self.tasks = queue.Queue()

        # Socket.IO (백엔드 수정 불가 가정, 수신 이벤트 이름만 사용)
        self.sio = socketio.Client(reconnection=True)
        self.sio.on('connect', lambda: self.get_logger().info('SocketIO connected'))
        self.sio.on('disconnect', lambda: self.get_logger().warn('SocketIO disconnected'))
        self.sio.on('plan_created', self._on_plan_created)   # {steps:[{type, ...}, ...]}
        self.sio.on('robot_plan', self._on_robot_plan)       # {path:[...]} or approach/exit/return
        threading.Thread(target=lambda: self.sio.connect(self.server, transports=['websocket']),
                         daemon=True).start()

        # 워커 스레드
        threading.Thread(target=self._worker, daemon=True).start()

        self.get_logger().info(
            f'Executor up: server={self.server}, map_frame={self.map_frame}, '
            f'servo(open={servo_open_angle}°, close={servo_close_angle}°)'
        )

    # ── 백엔드 연동 ─────────────────────────────────────────────
    def _refresh_spotmap(self):
        url = f'{self.server}/parking/api/spots'
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        self.spot_by_id.clear()
        self.spot_by_code.clear()
        for row in r.json():
            sid = int(row['id'])
            code = str(row.get('spot_code') or '').upper()
            x = float(row['x']); y = float(row['y'])
            self.spot_by_id[sid] = (x, y, code)
            if code:
                self.spot_by_code[code] = (x, y, sid)

    def _report_position(self, x: float, y: float):
        try:
            requests.post(f'{self.server}/robot/position',
                          json={'x': x, 'y': y}, timeout=3)
        except Exception as e:
            self.get_logger().warn(f'/robot/position report failed: {e}')

    # ── 소켓 수신: steps/plan → 큐 적재 ─────────────────────────
    def _on_plan_created(self, payload):
        steps = payload.get('steps') or []
        if not steps:
            return
        self.get_logger().info(f"plan_created: {len(steps)} step(s) queued")
        for st in steps:
            # 예상 형태:
            # {'type':'pick','spot': <id or 'A1'>}
            # {'type':'move','path':[ <id|spot_code|{x,y}> , ... ]}
            # {'type':'drop','spot': <id or 'A1'>}
            self.tasks.put(st)

    def _on_robot_plan(self, payload):
        # entry: {'path':[{'x':..,'y':..} or {'id':..} or {'spot_code':'A1'} ...]}
        # exit : {'approach': [...], 'exit':[...], 'return':[...]}
        def enqueue_path(lst):
            if not lst: return
            # robot_plan은 move로 변환해서 큐에 넣자
            self.tasks.put({'type': 'move', 'path': lst})
        if 'path' in payload: enqueue_path(payload.get('path'))
        for key in ('approach', 'exit', 'return'):
            if key in payload: enqueue_path(payload.get(key))
        self.get_logger().info("robot_plan queued")

    # ── 워커 루프 ───────────────────────────────────────────────
    def _worker(self):
        while rclpy.ok():
            step = self.tasks.get()
            try:
                typ = (step.get('type') or '').lower()
                if typ == 'pick':
                    self._exec_pick(step.get('spot'))
                elif typ == 'drop':
                    self._exec_drop(step.get('spot'))
                elif typ == 'move':
                    self._exec_move_path(step.get('path') or [])
                else:
                    self.get_logger().warn(f'Unknown step type: {typ}')
            except Exception as e:
                self.get_logger().error(f'Step execute error: {e}')

    # ── 실행 동작들 ─────────────────────────────────────────────
    def _resolve_spot(self, spot):  # spot: id(int-like) or code(str)
        if spot is None: return None
        try:
            sid = int(spot)
            return self.spot_by_id.get(sid)  # (x,y,code)
        except Exception:
            code = str(spot).upper()
            xyid = self.spot_by_code.get(code)  # (x,y,id)
            if xyid:
                x, y, _sid = xyid
                return (x, y, code)
            return None

    def _exec_pick(self, spot):
        info = self._resolve_spot(spot)
        if info:
            x, y, code = info
            self._goto_xy(x, y)
            self._report_position(x, y)
        self.servo.pick()
        self.get_logger().info(f'PICK done @ spot={spot}')

    def _exec_drop(self, spot):
        info = self._resolve_spot(spot)
        if info:
            x, y, code = info
            self._goto_xy(x, y)
            self._report_position(x, y)
        self.servo.drop()
        self.get_logger().info(f'DROP done @ spot={spot}')

    def _exec_move_path(self, path_list):
        """
        path_list 원소 허용:
          - 숫자(id)        → id로 좌표 찾기
          - 문자열(spot_code) → code로 좌표 찾기
          - 딕셔너리        → {'id':..} or {'spot_code':'A1'} or {'x':..,'y':..}
        각 웨이포인트 완료마다 /robot/position 보고
        """
        for p in path_list:
            x = y = None
            if isinstance(p, dict):
                if 'x' in p and 'y' in p:
                    x, y = float(p['x']), float(p['y'])
                elif 'id' in p:
                    info = self.spot_by_id.get(int(p['id'])) or (None, None, None)
                    x, y = info[0], info[1]
                elif 'spot_code' in p:
                    info = self.spot_by_code.get(str(p['spot_code']).upper())
                    if info: x, y = info[0], info[1]
            elif isinstance(p, (int, float)):
                info = self.spot_by_id.get(int(p)) or (None, None, None)
                x, y = info[0], info[1]
            else:
                # 문자열인 경우 spot_code로 본다
                info = self.spot_by_code.get(str(p).upper())
                if info: x, y = info[0], info[1]

            if x is None or y is None:
                self.get_logger().warn(f'Unknown waypoint: {p} (스팟맵 갱신 후 재시도)')
                try:
                    self._refresh_spotmap()
                    # 한 번 더
                    if isinstance(p, dict) and 'id' in p:
                        info = self.spot_by_id.get(int(p['id']))
                        if info: x, y = info[0], info[1]
                    elif isinstance(p, dict) and 'spot_code' in p:
                        info = self.spot_by_code.get(str(p['spot_code']).upper())
                        if info: x, y = info[0], info[1]
                    elif isinstance(p, (int, float)):
                        info = self.spot_by_id.get(int(p))
                        if info: x, y = info[0], info[1]
                    else:
                        info = self.spot_by_code.get(str(p).upper())
                        if info: x, y = info[0], info[1]
                except Exception:
                    pass

            if x is None or y is None:
                self.get_logger().error(f'Skip invalid waypoint: {p}')
                continue

            ok = self._goto_xy(x, y)
            self._report_position(x, y)
            self.get_logger().info(f'move waypoint {"OK" if ok else "FAIL"}: ({x},{y})')

    # ── Nav2 호출 ───────────────────────────────────────────────
    def _goto_xy(self, x: float, y: float, yaw_deg: float = 0.0) -> bool:
        if not self.nav.wait_for_server(timeout_sec=2.0):
            self.get_logger().error('Nav2 action server unavailable')
            return False
        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = self.map_frame
        goal.pose.header.stamp = self.get_clock().now().to_msg()
        goal.pose.pose.position.x = float(x)
        goal.pose.pose.position.y = float(y)
        qx, qy, qz, qw = quat_from_yaw(math.radians(yaw_deg))
        goal.pose.pose.orientation.x = qx
        goal.pose.pose.orientation.y = qy
        goal.pose.pose.orientation.z = qz
        goal.pose.pose.orientation.w = qw

        send_fut = self.nav.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_fut)
        gh = send_fut.result()
        if not gh or not gh.accepted:
            return False
        res_fut = gh.get_result_async()
        rclpy.spin_until_future_complete(self, res_fut)
        res = res_fut.result()
        return bool(res and res.result.result == 0)

# ───────────────────────────── main ─────────────────────────────
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--server', required=True, help='EC2 SocketIO/HTTP base (e.g., http://host:8000)')
    ap.add_argument('--map_frame', default='map')

    # 서보 설정 (pca_servo.py와 동일 톤)
    ap.add_argument('--servo-bus', type=int, default=1, help='I2C bus (/dev/i2c-<N>)')
    ap.add_argument('--servo-addr', type=lambda x:int(x,0), default=0x40, help='PCA9685 I2C addr (e.g., 0x40)')
    ap.add_argument('--servo-freq', type=int, default=50, help='PWM freq Hz')
    ap.add_argument('--servo-channel', type=int, default=0, help='channel 0-15')
    ap.add_argument('--servo-min-us', type=float, default=1000.0, help='0° pulse width (µs)')
    ap.add_argument('--servo-max-us', type=float, default=2000.0, help='180° pulse width (µs)')
    ap.add_argument('--servo-open-angle', type=float, default=0.0, help='drop(open) angle')
    ap.add_argument('--servo-close-angle', type=float, default=90.0, help='pick(close) angle')

    args = ap.parse_args()

    rclpy.init()
    node = BackendNav2Executor(
        server_url=args.server, map_frame=args.map_frame,
        servo_bus=args.servo_bus, servo_addr=args.servo_addr, servo_freq=args.servo_freq,
        servo_channel=args.servo_channel, servo_min_us=args.servo_min_us, servo_max_us=args.servo_max_us,
        servo_open_angle=args.servo_open_angle, servo_close_angle=args.servo_close_angle
    )
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__':
    main()
