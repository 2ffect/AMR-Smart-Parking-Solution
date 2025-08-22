# resources/ros_plan_publisher.py
# -*- coding: utf-8 -*-
"""
ros_plan_publisher.py - 한글 로그 + 서버 내장 초기화(init_ros_plan) 지원
- parking.py 수정 없이 Socket.IO 이벤트(robot_plan/plan_created)를 구독
- robot_plan을 표준 steps로 변환하여 plan_created로 재전송(ec2_robot.py가 일관된 steps로 소비)
- 웹소켓 우선 연결(설치됨), 실패 시 폴링으로 폴백
"""

import os
import json
import hashlib
import threading
import time
from typing import Any, Dict, List, Optional

import socketio  # python-socketio client

SERVER_URL = os.environ.get("SP_SERVER_URL", "http://localhost:8000")
ENV_TRANSPORTS = (os.environ.get("SP_TRANSPORTS") or "").strip().lower()

def _default_transports() -> List[str]:
    try:
        import websocket  # noqa: F401
        return ["websocket", "polling"]
    except Exception:
        return ["polling"]

def _parse_env_transports() -> Optional[List[str]]:
    if not ENV_TRANSPORTS:
        return None
    t = [x.strip() for x in ENV_TRANSPORTS.split(",") if x.strip()]
    t = [x for x in t if x in ("websocket", "polling")]
    return t or None

TRANSPORTS_PRIMARY = _parse_env_transports() or _default_transports()
TRANSPORTS_FALLBACK = ["polling"]

_sio = socketio.Client(reconnection=True, reconnection_attempts=0)
_last_plan_hash: Optional[str] = None
_lock = threading.Lock()
_started = False  # 중복 실행 방지

# ─────────── 유틸 ───────────
def _hash(obj: Dict[str, Any]) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def _wp_last_spot_code(path: List[Dict[str, Any]]) -> Optional[str]:
    for p in reversed(path or []):
        if isinstance(p, dict) and p.get("spot_code"):
            return str(p["spot_code"])
    return None

def _as_move(path: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"type": "move", "path": path or []}

def _maybe_pick(spot_code: Optional[str]) -> Optional[Dict[str, Any]]:
    if spot_code:
        return {"type": "pick", "spot": spot_code}
    return None

def _maybe_drop(spot_code: Optional[str]) -> Optional[Dict[str, Any]]:
    if spot_code:
        return {"type": "drop", "spot": spot_code}
    return None

# ───────── robot_plan → steps ─────────
def normalize_robot_plan_to_steps(payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    mode = (payload.get("mode") or "").lower()

    def steps_entry() -> List[Dict[str, Any]]:
        path = payload.get("path") or []
        steps: List[Dict[str, Any]] = []
        steps.append(_as_move(path))
        last_code = _wp_last_spot_code(path)
        if last_code and last_code not in ("ENTRY",):
            d = _maybe_drop(last_code)
            if d: steps.append(d)
        return steps

    def steps_exit() -> List[Dict[str, Any]]:
        approach = payload.get("approach") or []
        exit_path = payload.get("exit") or []
        ret = payload.get("return") or []
        steps: List[Dict[str, Any]] = []
        if approach:
            steps.append(_as_move(approach))
        from_code = _wp_last_spot_code(approach)  # 확실하지 않음
        if from_code:
            p = _maybe_pick(from_code)
            if p: steps.append(p)
        if exit_path:
            steps.append(_as_move(exit_path))
        last_exit = _wp_last_spot_code(exit_path)
        if last_exit and last_exit == "EXIT":
            d = _maybe_drop("EXIT")
            if d: steps.append(d)
        if ret:
            steps.append(_as_move(ret))
        return steps

    def steps_move() -> List[Dict[str, Any]]:
        approach = payload.get("approach") or []
        move = payload.get("move") or []
        ret = payload.get("return") or []
        steps: List[Dict[str, Any]] = []
        if approach:
            steps.append(_as_move(approach))
            from_code = _wp_last_spot_code(approach)  # 확실하지 않음
            p = _maybe_pick(from_code)
            if p: steps.append(p)
        if move:
            steps.append(_as_move(move))
            to_code = _wp_last_spot_code(move)       # 확실하지 않음
            d = _maybe_drop(to_code)
            if d: steps.append(d)
        if ret:
            steps.append(_as_move(ret))
        return steps

    if mode == "entry":
        st = steps_entry()
    elif mode == "exit":
        st = steps_exit()
    elif mode == "move":
        st = steps_move()
    else:
        return None

    return {"steps": st}

# ───────── Socket.IO 핸들러(한글 로그) ─────────
@_sio.event
def connect():
    print(f"[ros_plan_publisher] 서버에 연결됨 → {SERVER_URL}")

@_sio.event
def disconnect():
    print("[ros_plan_publisher] 서버와의 연결이 끊어졌음")

@_sio.on("plan_created")
def on_plan_created(data):
    try:
        n = len(data.get("steps") or [])
    except Exception:
        n = 0
    print(f"[ros_plan_publisher] plan_created 수신 (총 {n} 단계) → 전송")

# @_sio.on("robot_plan")
# def on_robot_plan(data):
#     try:
#         std = normalize_robot_plan_to_steps(data or {})
#         if not std:
#             print("[ros_plan_publisher] robot_plan 변환 불가 → 건너뜀")
#             return

#         payload = {"mode": data.get("mode"), "car_number": data.get("car_number"), **std}
#         ph = _hash(payload)
#         global _last_plan_hash
#         with _lock:
#             if _last_plan_hash and _last_plan_hash == ph:
#                 return
#             _last_plan_hash = ph

#         _sio.emit("plan_created", payload)
#         print(f"[ros_plan_publisher] robot_plan 변환 완료 → plan_created 재전송 ({len(std['steps'])} 단계) | 모드 = {data.get('mode')}")
#     except Exception as e:
#         print(f"[ros_plan_publisher] 변환/전송 중 오류: {e}")

@_sio.on("robot_plan")
def on_robot_plan(data):
    try:
        std = normalize_robot_plan_to_steps(data or {})
        if not std:
            print("[ros_plan_publisher] robot_plan 변환 불가 → 건너뜀")
            return

        # ROS 예약어 변환
        mode = (data.get("mode") or "").lower()
        if mode == "entry":
            ros_mode = "first"
        elif mode == "exit":
            ros_mode = "second"
        else:
            ros_mode = mode  # move 같은 경우 그대로 둠

        payload = {
            "mode": mode,               # 원본 모드
            "ros_plan_type": ros_mode,  # ROS 예약어 (first/second)
            "car_number": data.get("car_number"),
            **std
        }

        ph = _hash(payload)
        global _last_plan_hash
        with _lock:
            if _last_plan_hash and _last_plan_hash == ph:
                return
            _last_plan_hash = ph

        # plan_created 로 재전송
        _sio.emit("plan_created", payload)
        print(f"[ros_plan_publisher] robot_plan 변환 완료 → plan_created 재전송 "
              f"({len(std['steps'])} 단계) | 모드 = {mode}, ROS 예약어 = {ros_mode}")
    except Exception as e:
        print(f"[ros_plan_publisher] 변환/전송 중 오류: {e}")


# ───────── 실행/초기화 ─────────
def _try_connect(transports: List[str]) -> bool:
    try:
        _sio.connect(
            SERVER_URL,
            wait=True,
            wait_timeout=10,
            transports=transports,
            socketio_path="/socket.io",  # 경로 명시
        )
        return True
    except Exception as e:
        print(f"[ros_plan_publisher] 연결 실패(전송수단={transports}): {e}")
        return False

def _client_loop():
    print("[ros_plan_publisher] 서버 주소:", SERVER_URL)

    if _try_connect(TRANSPORTS_PRIMARY):
        _sio.wait()
        return

    if TRANSPORTS_PRIMARY != TRANSPORTS_FALLBACK:
        print("[ros_plan_publisher] 폴백 시도: polling")
        if _try_connect(TRANSPORTS_FALLBACK):
            _sio.wait()
            return

    print("[ros_plan_publisher] 모든 접속 시도가 실패했습니다. (네트워크/서버 상태 및 패키지 확인 요망)")

def init_ros_plan(app=None, socketio=None, server_url: Optional[str] = None):
    global _started, SERVER_URL
    if server_url:
        SERVER_URL = server_url.rstrip("/")
    if _started:
        print("[ros_plan_publisher] 이미 실행 중이므로 init_ros_plan 생략")
        return
    _started = True
    th = threading.Thread(target=_client_loop, daemon=True)
    th.start()
    print("[ros_plan_publisher] 초기화 완료(백그라운드 연결 시작)")

def main():
    init_ros_plan(server_url=os.environ.get("SP_SERVER_URL", SERVER_URL))
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
