#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import threading
import queue
import time
from typing import Any, Dict, List, Optional, Union

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

import requests
import socketio

Step = Dict[str, Any]
PathElt = Union[int, float, str, Dict[str, Any]]

DONE_STATE = "DONE"


class EC2Bridge(Node):
    """
    plan_created 이벤트(steps 전체)를 받아서 /grid, /pd를 순차 퍼블리시.
    - 항상 '보냄 → /state_check == DONE 대기 → 다음' 순서로 실행
    - move.path 가 id 배열이면 EC2 REST로 id→spot_code 변환
    """

    def __init__(self, server_url: str):
        super().__init__('ec2_bridge')
        self.server = server_url.rstrip('/')

        # ROS pubs/subs
        self.pub_grid = self.create_publisher(String, '/grid', 10)
        self.pub_pd   = self.create_publisher(String, '/pd',   10)
        self.sub_state = self.create_subscription(String, '/state_check', self._on_state, 10)

         # 새 퍼블리셔
        self.pub_mode = self.create_publisher(String, '/state_check', 10)

        # 몇 번째 plan_created 받았는지 세는 카운터
        self._plan_count = 0

        # 내부 상태
        self._state_lock = threading.Lock()
        self._last_state: str = "IDLE"
        self._done_cv = threading.Condition(self._state_lock)

        # steps 큐
        self._steps_q: "queue.Queue[Step]" = queue.Queue()

        # spot 맵
        self.id_to_code: Dict[int, str] = {}
        self.code_to_id: Dict[str, int] = {}
        self._refresh_spotmap()

        # Socket.IO
        self.sio = socketio.Client(reconnection=True)
        self.sio.on('connect', lambda: self.get_logger().info('Bridge: SocketIO connected'))
        self.sio.on('disconnect', lambda: self.get_logger().warn('Bridge: SocketIO disconnected'))
        # 오직 plan_created 만 처리
        self.sio.on('plan_created', self._on_plan_created)

        threading.Thread(target=self._sio_connect_bg, daemon=True).start()
        threading.Thread(target=self._worker, daemon=True).start()

        self.get_logger().info(f'EC2Bridge up: server={self.server}')

    # ---------- EC2 연결 ----------
    def _sio_connect_bg(self):
        try:
            self.sio.connect(self.server,
            socketio_path="socket.io",       # 기본 엔드포인트 지정
            transports=["websocket"],
            )
            # polling 대신 websocket 강제)
        except Exception as e:
            self.get_logger().error(f'Socket.IO connect failed: {e}')

    def _refresh_spotmap(self):
        try:
            r = requests.get(f"{self.server}/parking/api/spots", timeout=5)
            r.raise_for_status()
            self.id_to_code.clear()
            self.code_to_id.clear()
            for row in r.json():
                sid = int(row['id'])
                code = str(row.get('spot_code') or '').upper()
                if code:
                    self.id_to_code[sid] = code
                    self.code_to_id[code] = sid
            self.get_logger().info(f"Loaded {len(self.id_to_code)} spot mappings")
        except Exception as e:
            self.get_logger().warn(f"spotmap refresh failed: {e}")

    # ---------- Socket 이벤트 ----------
    def _on_plan_created(self, payload: Dict[str, Any]):
        steps = payload.get('steps') or []
        if not steps:
            self.get_logger().warn("plan_created with empty steps")
            return

        # 카운터 증가
        self._plan_count += 1
        mode_msg = String()

        if self._plan_count == 1:
            mode_msg.data = "first"
            self.pub_mode.publish(mode_msg)
            self.get_logger().info("→ /state_check: first")
        elif self._plan_count == 2:
            mode_msg.data = "second"
            self.pub_mode.publish(mode_msg)
            self.get_logger().info("→ /state_check: second")
        else:
            self.get_logger().warn(f"Extra plan_created received (count={self._plan_count})")

        self.get_logger().info(f"[plan_created] {len(steps)} step(s) queued")
        for st in steps:
            self._steps_q.put(st)


    # ---------- /state_check ----------
    def _on_state(self, msg: String):
        with self._state_lock:
            self._last_state = (msg.data or "").strip()
            if self._last_state == DONE_STATE:
                self._done_cv.notify_all()

    def _wait_done(self, note: str, timeout: float = 180.0) -> bool:
        t0 = time.time()
        with self._state_lock:
            while True:
                if self._last_state == DONE_STATE:
                    return True
                remain = timeout - (time.time() - t0)
                if remain <= 0:
                    self.get_logger().error(f"Timeout waiting DONE ({note})")
                    return False
                self._done_cv.wait(timeout=remain)

    # ---------- ROS 퍼블리시 ----------
    def _publish_grid(self, code: str):
        code = str(code).upper()
        msg = String(); msg.data = code
        self.pub_grid.publish(msg)
        self.get_logger().info(f"→ /grid: {code}")

    def _publish_pd(self, cmd: str):
        cmd = cmd.strip().lower()
        msg = String(); msg.data = cmd
        self.pub_pd.publish(msg)
        self.get_logger().info(f"→ /pd: {cmd}")

    # ---------- 유틸 ----------
    def _resolve_code(self, elt: PathElt) -> Optional[str]:
        try:
            if isinstance(elt, dict):
                if 'spot_code' in elt:
                    return str(elt['spot_code']).upper()
                if 'id' in elt:
                    return self.id_to_code.get(int(elt['id']))
            elif isinstance(elt, (int, float)):
                return self.id_to_code.get(int(elt))
            else:
                return str(elt).upper()
        except Exception:
            pass
        return None

    # ---------- 스텝 실행 ----------
    def _exec_pick(self, step: Step):
        code = step.get('spot_code')
        if not code and 'spot' in step:
            code = self.id_to_code.get(int(step['spot']))
        if code:
            self._publish_grid(code)
            self._wait_done(f"pre-pick move {code}")
        self._publish_pd("pickup")
        self._wait_done("pickup")

    def _exec_drop(self, step: Step):
        code = step.get('spot_code')
        if not code and 'spot' in step:
            code = self.id_to_code.get(int(step['spot']))
        if code:
            self._publish_grid(code)
            self._wait_done(f"pre-drop move {code}")
        self._publish_pd("drop")
        self._wait_done("drop")

    def _exec_move(self, step: Step):
        raw_path: List[PathElt] = step.get('path') or []
        if not raw_path:
            self.get_logger().warn("move with empty path")
            return
        codes: List[str] = []
        for p in raw_path:
            c = self._resolve_code(p)
            if not c:
                self._refresh_spotmap()
                c = self._resolve_code(p)
            if not c:
                self.get_logger().error(f"Unknown path element: {p}")
                continue
            codes.append(c)
        for c in codes:
            self._publish_grid(c)
            self._wait_done(f"move {c}")

    # ---------- 워커 ----------
    def _worker(self):
        while rclpy.ok():
            step = self._steps_q.get()
            typ = (step.get('type') or '').lower()
            try:
                if typ == 'pick':
                    self._exec_pick(step)
                elif typ == 'move':
                    self._exec_move(step)
                elif typ == 'drop':
                    self._exec_drop(step)
                else:
                    self.get_logger().warn(f"Unknown step type: {typ}")
            except Exception as e:
                self.get_logger().error(f"Step error ({typ}): {e}")


def main():
    import argparse, os
    # 우리 인자만 먼저 파싱하고, 나머지(ROS의 --ros-args 등)는 unknown으로 남긴다
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('--server', required=False, help='EC2 base URL (e.g., http://host:8000)')
    args, unknown = ap.parse_known_args()

    # 기본값: 환경변수 → 로컬 기본
    server = args.server or os.getenv('EC2_SERVER') or 'http://localhost:8000'

    # ROS 인자는 rclpy로 넘겨야 하니 unknown을 전달
    rclpy.init(args=unknown)
    node = EC2Bridge(server_url=server)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

