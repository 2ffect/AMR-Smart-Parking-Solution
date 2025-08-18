# # entry_test.py  (부드러운 프레임 이동: 1칸 3초, N FPS로 보간)
# import os, time, json, sys, requests
# from typing import Dict, List, Tuple

# # ===== 설정 =====
# BASE_URL   = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
# TIMEOUT_S  = float(os.getenv("TIMEOUT_S", "5"))

# # 입차 요청용
# CAR_NUMBER = os.getenv("CAR_NUMBER", "123가 4567")
# PLAN_KEY   = os.getenv("PLAN_KEY",  "entry_line1")

# # 경로 정의 (manual_plans.py 의 path_codes와 동일)
# # 기본: entry_line1 → ["ENTRY","A1","A2","B2"]
# ROUTE_RAW  = os.getenv("ROUTE", '["ENTRY", "A1", "A2", "B2"]')

# # 부드러움/속도 제어
# # 1칸(웨이포인트→다음 웨이포인트) 이동에 걸리는 시간(초)
# PER_HOP_SEC = float(os.getenv("PER_HOP_SEC", "3.0"))   # 기본 3초/칸
# FPS         = float(os.getenv("FPS", "15"))            # 초당 프레임(좌표전송) 수: 15Hz 권장
# SLEEP_FAIL  = float(os.getenv("SLEEP_FAIL", "0.15"))   # 실패시 잠깐 대기 후 재시도

# # 커밋 정책
# # - 구간 끝에서 커밋할지(기본: Yes)
# # - 중간 웨이포인트에서도 커밋할지(기본: No → 마지막 웨이포인트에서만 커밋)
# COMMIT_AT_WAYPOINT      = os.getenv("COMMIT_AT_WAYPOINT", "1") == "1"
# COMMIT_INTERMEDIATE_HOPS = os.getenv("COMMIT_INTERMEDIATE", "0") == "1"

# # 엔드포인트
# DETECT_URL = f"{BASE_URL}/parking/detect"
# MAP_URL    = f"{BASE_URL}/robot/map"
# POS_URL    = f"{BASE_URL}/robot/position"
# MARK_URL   = f"{BASE_URL}/robot/mark-spot"

# session = requests.Session()

# def parse_route(raw: str) -> List[str]:
#     try:
#         arr = json.loads(raw)
#         if isinstance(arr, list) and all(isinstance(x, str) for x in arr):
#             return arr
#     except Exception:
#         pass
#     return [s.strip() for s in raw.split(",") if s.strip()]

# def fetch_map() -> Dict[str, Tuple[int,int]]:
#     """{"A1":[x,y], ...} → {"A1":(x,y)}"""
#     try:
#         r = session.get(MAP_URL, timeout=TIMEOUT_S)
#         r.raise_for_status()
#         data = r.json()
#         return {code: (int(xy[0]), int(xy[1])) for code, xy in data.items()}
#     except Exception as e:
#         print(f"[ERR] /robot/map 실패: {e}", file=sys.stderr)
#         return {}

# def post_pos(code_hint: str, x: float, y: float) -> bool:
#     try:
#         res = session.post(POS_URL, json={"x": float(x), "y": float(y)}, timeout=TIMEOUT_S)
#         return (200 <= res.status_code < 300)
#     except Exception as e:
#         print(f"[ERR] position 실패 {code_hint}: {e}", file=sys.stderr)
#         return False

# def mark_spot(code: str) -> bool:
#     try:
#         res = session.post(MARK_URL, json={"spot_code": code}, timeout=TIMEOUT_S)
#         print(f"[COMMIT] {code:<6} -> {res.status_code} {res.text[:120]}")
#         return (200 <= res.status_code < 300)
#     except Exception as e:
#         print(f"[ERR] mark-spot 실패 {code}: {e}", file=sys.stderr)
#         return False

# def move_smooth_segment(code_from: str,
#                         code_to: str,
#                         xy_from: Tuple[int,int],
#                         xy_to: Tuple[int,int],
#                         commit_end: bool) -> None:
#     """
#     code_from → code_to 구간을 PER_HOP_SEC 동안 FPS Hz로 보간하여 /robot/position 전송.
#     commit_end=True일 때만 마지막에 mark-spot(commit) 실행.
#     """
#     x0, y0 = float(xy_from[0]), float(xy_from[1])
#     x1, y1 = float(xy_to[0]), float(xy_to[1])

#     frames = max(1, int(PER_HOP_SEC * FPS))
#     dt = PER_HOP_SEC / frames

#     # 1프레임씩 보간 좌표 전송
#     for i in range(1, frames + 1):
#         t = i / frames
#         x = x0 + (x1 - x0) * t
#         y = y0 + (y1 - y0) * t
#         ok = post_pos(code_to, x, y)
#         if not ok:
#             time.sleep(SLEEP_FAIL)
#             post_pos(code_to, x, y)
#         time.sleep(dt)

#     # 마지막은 정확한 격자 좌표로 한 번 더
#     end_ok = post_pos(code_to, x1, y1)
#     if not end_ok:
#         time.sleep(SLEEP_FAIL)
#         post_pos(code_to, x1, y1)

#     if COMMIT_AT_WAYPOINT and commit_end:
#         mark_spot(code_to)

# def run_route_smooth(route: List[str], spot_map: Dict[str, Tuple[int,int]]) -> None:
#     missing = [c for c in route if c not in spot_map]
#     if missing:
#         print(f"[WARN] DB 좌표 없는 코드 스킵: {missing}", file=sys.stderr)

#     if not route: return

#     # 시작점(예: ENTRY)은 '초기 위치 보고'만 하고 커밋하지 않음
#     if route[0] in spot_map:
#         x0, y0 = spot_map[route[0]]
#         post_pos(route[0], x0, y0)

#     # 인접 웨이포인트별로 부드럽게 이동
#     last_idx = len(route) - 2
#     for i in range(len(route) - 1):
#         a, b = route[i], route[i + 1]
#         if a not in spot_map or b not in spot_map:
#             print(f"[SKIP] 좌표 없음: {a}→{b}")
#             continue
#         # 마지막 hop에만 커밋(기본). 필요하면 COMMIT_INTERMEDIATE_HOPS=1로 중간도 커밋 가능
#         commit_this_hop = (i == last_idx) or COMMIT_INTERMEDIATE_HOPS
#         print(f"[MOVE] {a} → {b}  (≈{PER_HOP_SEC:.1f}s, {int(FPS)} FPS, commit={commit_this_hop})")
#         move_smooth_segment(a, b, spot_map[a], spot_map[b], commit_end=commit_this_hop)

# def main():
#     print(f"[TEST] BASE={BASE_URL} CAR={CAR_NUMBER} PLAN={PLAN_KEY} "
#           f"PER_HOP_SEC={PER_HOP_SEC}s FPS={int(FPS)} "
#           f"COMMIT_AT_WAYPOINT={int(COMMIT_AT_WAYPOINT)} "
#           f"COMMIT_INTERMEDIATE={int(COMMIT_INTERMEDIATE_HOPS)}")

#     route = parse_route(ROUTE_RAW)
#     if not route:
#         print("[ABORT] ROUTE가 비어 있습니다. env ROUTE를 확인하세요.", file=sys.stderr)
#         return

#     # 1) 입차 detect (입차 시나리오일 때)
#     payload = {"car_number": CAR_NUMBER, "plan_key": PLAN_KEY}
#     try:
#         print(f"[DETECT] POST {DETECT_URL} {payload}")
#         res = session.post(DETECT_URL, json=payload, timeout=TIMEOUT_S)
#         print(f"[DETECT] {res.status_code} {res.text[:160]}")
#         # detect는 '플랜 생성만' 하고 로봇 텔레포트는 서버에서 안 하도록 수정되어 있어야 함
#     except Exception as e:
#         print(f"[WARN] detect 요청 실패: {e}. 계속 주행만 수행합니다.", file=sys.stderr)

#     # 2) 맵 로드
#     spot_map = fetch_map()
#     if not spot_map:
#         print("[ABORT] /robot/map 실패로 주행을 중단합니다.", file=sys.stderr)
#         return

#     # 3) 부드러운 주행
#     print("[RUN ] route ->", route)
#     run_route_smooth(route, spot_map)
#     print("[DONE]입차 시나리오 완료")

# if __name__ == "__main__":
#     main()

# # entry_test.py  (부드러운 프레임 이동: 1칸 3초, N FPS로 보간)
# import os, time, json, sys, requests
# from typing import Dict, List, Tuple

# # ===== 설정 =====
# BASE_URL   = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
# TIMEOUT_S  = float(os.getenv("TIMEOUT_S", "5"))

# # 입차 요청용
# CAR_NUMBER = os.getenv("CAR_NUMBER", "123가 4567")
# PLAN_KEY   = os.getenv("PLAN_KEY",  "entry_line1")

# # 경로 정의 (manual_plans.py 의 path_codes와 동일)
# # 기본: entry_line1 → ["ENTRY","A1","A2","B2"]
# ROUTE_RAW  = os.getenv("ROUTE", '["ENTRY", "A1", "A2", "B2"]')

# # 부드러움/속도 제어
# # 1칸(웨이포인트→다음 웨이포인트) 이동에 걸리는 시간(초)
# PER_HOP_SEC = float(os.getenv("PER_HOP_SEC", "3.0"))   # 기본 3초/칸
# FPS         = float(os.getenv("FPS", "15"))            # 초당 프레임(좌표전송) 수: 15Hz 권장
# SLEEP_FAIL  = float(os.getenv("SLEEP_FAIL", "0.15"))   # 실패시 잠깐 대기 후 재시도

# # 커밋 정책
# # - 구간 끝에서 커밋할지(기본: Yes)
# # - 중간 웨이포인트에서도 커밋할지(기본: No → 마지막 웨이포인트에서만 커밋)
# COMMIT_AT_WAYPOINT      = os.getenv("COMMIT_AT_WAYPOINT", "1") == "1"
# COMMIT_INTERMEDIATE_HOPS = os.getenv("COMMIT_INTERMEDIATE", "0") == "1"

# # 엔드포인트
# # DETECT_URL = f"{BASE_URL}/parking/detect"
# DETECT_URL = f"{BASE_URL}/emit/plan_created"
# MAP_URL    = f"{BASE_URL}/robot/map"
# POS_URL    = f"{BASE_URL}/robot/position"
# MARK_URL   = f"{BASE_URL}/robot/mark-spot"

# session = requests.Session()

# def parse_route(raw: str) -> List[str]:
#     try:
#         arr = json.loads(raw)
#         if isinstance(arr, list) and all(isinstance(x, str) for x in arr):
#             return arr
#     except Exception:
#         pass
#     return [s.strip() for s in raw.split(",") if s.strip()]

# def fetch_map() -> Dict[str, Tuple[int,int]]:
#     """{"A1":[x,y], ...} → {"A1":(x,y)}"""
#     try:
#         r = session.get(MAP_URL, timeout=TIMEOUT_S)
#         r.raise_for_status()
#         data = r.json()
#         return {code: (int(xy[0]), int(xy[1])) for code, xy in data.items()}
#     except Exception as e:
#         print(f"[ERR] /robot/map 실패: {e}", file=sys.stderr)
#         return {}

# def post_pos(code_hint: str, x: float, y: float) -> bool:
#     try:
#         res = session.post(POS_URL, json={"x": float(x), "y": float(y)}, timeout=TIMEOUT_S)
#         return (200 <= res.status_code < 300)
#     except Exception as e:
#         print(f"[ERR] position 실패 {code_hint}: {e}", file=sys.stderr)
#         return False

# def mark_spot(code: str) -> bool:
#     try:
#         res = session.post(MARK_URL, json={"spot_code": code}, timeout=TIMEOUT_S)
#         print(f"[COMMIT] {code:<6} -> {res.status_code} {res.text[:120]}")
#         return (200 <= res.status_code < 300)
#     except Exception as e:
#         print(f"[ERR] mark-spot 실패 {code}: {e}", file=sys.stderr)
#         return False

# def move_smooth_segment(code_from: str,
#                         code_to: str,
#                         xy_from: Tuple[int,int],
#                         xy_to: Tuple[int,int],
#                         commit_end: bool) -> None:
#     """
#     code_from → code_to 구간을 PER_HOP_SEC 동안 FPS Hz로 보간하여 /robot/position 전송.
#     commit_end=True일 때만 마지막에 mark-spot(commit) 실행.
#     """
#     x0, y0 = float(xy_from[0]), float(xy_from[1])
#     x1, y1 = float(xy_to[0]), float(xy_to[1])

#     frames = max(1, int(PER_HOP_SEC * FPS))
#     dt = PER_HOP_SEC / frames

#     # 1프레임씩 보간 좌표 전송
#     for i in range(1, frames + 1):
#         t = i / frames
#         x = x0 + (x1 - x0) * t
#         y = y0 + (y1 - y0) * t
#         ok = post_pos(code_to, x, y)
#         if not ok:
#             time.sleep(SLEEP_FAIL)
#             post_pos(code_to, x, y)
#         time.sleep(dt)

#     # 마지막은 정확한 격자 좌표로 한 번 더
#     end_ok = post_pos(code_to, x1, y1)
#     if not end_ok:
#         time.sleep(SLEEP_FAIL)
#         post_pos(code_to, x1, y1)

#     if COMMIT_AT_WAYPOINT and commit_end:
#         mark_spot(code_to)

# def run_route_smooth(route: List[str], spot_map: Dict[str, Tuple[int,int]]) -> None:
#     missing = [c for c in route if c not in spot_map]
#     if missing:
#         print(f"[WARN] DB 좌표 없는 코드 스킵: {missing}", file=sys.stderr)

#     if not route: return

#     # 시작점(예: ENTRY)은 '초기 위치 보고'만 하고 커밋하지 않음
#     if route[0] in spot_map:
#         x0, y0 = spot_map[route[0]]
#         post_pos(route[0], x0, y0)

#     # 인접 웨이포인트별로 부드럽게 이동
#     last_idx = len(route) - 2
#     for i in range(len(route) - 1):
#         a, b = route[i], route[i + 1]
#         if a not in spot_map or b not in spot_map:
#             print(f"[SKIP] 좌표 없음: {a}→{b}")
#             continue
#         # 마지막 hop에만 커밋(기본). 필요하면 COMMIT_INTERMEDIATE_HOPS=1로 중간도 커밋 가능
#         commit_this_hop = (i == last_idx) or COMMIT_INTERMEDIATE_HOPS
#         print(f"[MOVE] {a} → {b}  (≈{PER_HOP_SEC:.1f}s, {int(FPS)} FPS, commit={commit_this_hop})")
#         move_smooth_segment(a, b, spot_map[a], spot_map[b], commit_end=commit_this_hop)

# def main():
#     print(f"[TEST] BASE={BASE_URL} CAR={CAR_NUMBER} PLAN={PLAN_KEY}")

#     route = parse_route(ROUTE_RAW)
#     if not route:
#         print("[ABORT] ROUTE가 비어 있습니다.", file=sys.stderr)
#         return

#     # 1) 입차 detect (테스트용으로 steps 직접 보냄)
#     payload = {
#         "plan": PLAN_KEY,   # ✅ plan 추가
#         "car_number": CAR_NUMBER,  # 차량 번호도 같이 주면 구분 가능
#         "steps": [
#             {"type": "pick", "spot": "0-0"},
#             {"type": "move", "path": [{"spot_code": "0-0"}, {"spot_code": "0-1"}, ]},
#             {"type": "move", "path": [{"spot_code": "0-2"}]},
#             {"type": "drop", "spot": "0-2"}
#         ]
#     }
#     try:
#         print(f"[DETECT] POST {DETECT_URL} {payload}")
#         res = session.post(DETECT_URL, json=payload, timeout=TIMEOUT_S)
#         print(f"[DETECT] {res.status_code} {res.text[:160]}")
#     except Exception as e:
#         print(f"[WARN] detect 요청 실패: {e}. 계속 주행만 수행합니다.", file=sys.stderr)

#     # 2) 맵 로드
#     spot_map = fetch_map()
#     if not spot_map:
#         print("[ABORT] /robot/map 실패로 주행을 중단합니다.", file=sys.stderr)
#         return

#     # 3) 부드러운 주행
#     print("[RUN ] route ->", route)
#     run_route_smooth(route, spot_map)
#     print("[DONE]입차 시나리오 완료")


# if __name__ == "__main__":
#     main()


# entry_test.py
# v1 step("x-y") 생성 + 서버 실제 엔드포인트(/parking/detect, /robot/map, /robot/position, /robot/mark-spot)만 사용
import os, time, json, sys, requests
from typing import Dict, List, Tuple

# ===== 설정 =====
BASE_URL   = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
TIMEOUT_S  = float(os.getenv("TIMEOUT_S", "5"))

CAR_NUMBER = os.getenv("CAR_NUMBER", "108보 2003")    # DB 포맷 맞춰 공백 없이
PLAN_KEY   = os.getenv("PLAN_KEY",  "entry_line1")
ROUTE_RAW  = os.getenv("ROUTE", '["ENTRY","A1","A2","B2"]')  # 사람친화 코드 시퀀스

# 프론트 노출용 시뮬(로봇이 좌표를 안 보낼 때)
SIMULATE_MOVES = os.getenv("SIMULATE_MOVES", "1") == "1"
PER_HOP_SEC    = float(os.getenv("PER_HOP_SEC", "3.0"))
FPS            = float(os.getenv("FPS", "15"))
SLEEP_FAIL     = float(os.getenv("SLEEP_FAIL", "0.10"))

# 엔드포인트 (parking.py 에 실제 존재)
DETECT_URL = f"{BASE_URL}/parking/detect"
MAP_URL    = f"{BASE_URL}/robot/map"
POS_URL    = f"{BASE_URL}/robot/position"
MARK_URL   = f"{BASE_URL}/robot/mark-spot"

session = requests.Session()

# ===== 유틸 =====
def parse_route(raw: str) -> List[str]:
    try:
        arr = json.loads(raw)
        if isinstance(arr, list) and all(isinstance(x, str) for x in arr):
            return arr
    except Exception:
        pass
    return [s.strip() for s in raw.split(",") if s.strip()]

def fetch_map() -> Dict[str, Tuple[int,int]]:
    """{"A1":[0,1], ...} -> {"A1": (0,1)}"""
    try:
        r = session.get(MAP_URL, timeout=TIMEOUT_S)
        r.raise_for_status()
        data = r.json()
        return {code: (int(xy[0]), int(xy[1])) for code, xy in data.items()}
    except Exception as e:
        print(f"[ERR] /robot/map 실패: {e}", file=sys.stderr)
        return {}

def to_grid_code(name_code: str, spot_map: Dict[str, Tuple[int,int]]) -> str:
    """사람친화 코드(ENTRY,A1,...) -> v1 "x-y" 문자열"""
    if name_code not in spot_map:
        raise KeyError(f"좌표 없음: {name_code}")
    x, y = spot_map[name_code]
    return f"{int(x)}-{int(y)}"

def post_robot_position_xy(x: float, y: float):
    """/robot/position 으로 숫자 좌표를 보내 프론트에 위치 노출 및 상태머신 트리거"""
    try:
        r = session.post(POS_URL, json={"x": float(x), "y": float(y)}, timeout=TIMEOUT_S)
        ok = 200 <= r.status_code < 300
        if not ok:
            print(f"[ERR] robot_position 응답: {r.status_code} {r.text[:160]}", file=sys.stderr)
        return ok
    except Exception as e:
        print(f"[ERR] robot_position 실패: {e}", file=sys.stderr)
        return False

def mark_spot_by_name(name_code: str) -> bool:
    """최종 목적지 도착/텔레포트 확정 커밋"""
    try:
        r = session.post(MARK_URL, json={"spot_code": name_code}, timeout=TIMEOUT_S)
        print(f"[COMMIT] {name_code:<6} -> {r.status_code} {r.text[:120]}")
        return 200 <= r.status_code < 300
    except Exception as e:
        print(f"[ERR] mark-spot 실패 {name_code}: {e}", file=sys.stderr)
        return False

# ===== v1 step("x-y") 생성 =====
def build_steps_v1_grid(route_names: List[str], spot_map: Dict[str, Tuple[int,int]]) -> List[dict]:
    """
    route_names: ['ENTRY','A1','A2','B2']
    out (v1): [
      {"type":"pick","spot":"0-0"},
      {"type":"move","path":[{"spot_code":"0-0"},{"spot_code":"0-1"}]},
      ...,
      {"type":"drop","spot":"1-2"},
    ]
    """
    if len(route_names) < 2:
        raise ValueError("ROUTE는 최소 2개 spot_code(시작/종료)가 필요합니다.")
    grid = [to_grid_code(n, spot_map) for n in route_names]
    steps: List[dict] = [{"type": "pick", "spot": grid[0]}]
    for i in range(len(grid) - 1):
        a, b = grid[i], grid[i+1]
        steps.append({"type": "move", "path": [{"spot_code": a}, {"spot_code": b}]})
    steps.append({"type": "drop", "spot": grid[-1]})
    return steps

# ===== 프론트 노출용 시뮬(좌표 보간) =====
def simulate_route_motion(route_names: List[str], spot_map: Dict[str, Tuple[int,int]]):
    frames = max(1, int(PER_HOP_SEC * FPS))
    dt = PER_HOP_SEC / frames

    # 시작 위치 1회 표기
    sx, sy = spot_map[route_names[0]]
    post_robot_position_xy(sx, sy)

    for i in range(len(route_names) - 1):
        a, b = route_names[i], route_names[i+1]
        if a not in spot_map or b not in spot_map:
            print(f"[SKIP] 좌표 없음: {a}→{b}")
            continue
        (x0, y0) = map(float, spot_map[a])
        (x1, y1) = map(float, spot_map[b])

        print(f"[SIM ] {a} → {b}  (≈{PER_HOP_SEC:.1f}s, {int(FPS)} FPS)")
        for k in range(1, frames + 1):
            t = k / frames
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            ok = post_robot_position_xy(x, y)
            if not ok:
                time.sleep(SLEEP_FAIL)
                post_robot_position_xy(x, y)
            time.sleep(dt)

        # 마지막 정좌표 고정
        post_robot_position_xy(x1, y1)

# ===== main =====
def main():
    print(f"[TEST] BASE={BASE_URL} CAR={CAR_NUMBER} PLAN={PLAN_KEY} SIMULATE_MOVES={int(SIMULATE_MOVES)}")

    # 0) 경로 파싱
    route_names = parse_route(ROUTE_RAW)
    if len(route_names) < 2:
        print("[ABORT] ROUTE가 비어있거나 hop이 부족합니다.", file=sys.stderr)
        return

    # 1) 맵
    spot_map = fetch_map()
    if not spot_map:
        print("[ABORT] /robot/map 실패", file=sys.stderr)
        return

    # 2) v1 step("x-y") 생성 (로그 출력/검증용)
    try:
        steps = build_steps_v1_grid(route_names, spot_map)
    except Exception as e:
        print(f"[ABORT] step 생성 실패: {e}", file=sys.stderr)
        return

    print("[STEP] v1 steps (x-y):")
    print(json.dumps(steps, ensure_ascii=False, indent=2))

    # 3) 서버 플로우 시작 (/parking/detect) → 서버가 ACTIVE_CARRIES/plan_created/robot_plan을 처리
    try:
        payload = {"car_number": CAR_NUMBER, "plan_key": PLAN_KEY}
        print(f"[DETECT] POST {DETECT_URL} {payload}")
        r = session.post(DETECT_URL, json=payload, timeout=TIMEOUT_S)
        print(f"[DETECT] {r.status_code} {r.text[:160]}")
    except Exception as e:
        print(f"[WARN] detect 실패(계속 진행): {e}", file=sys.stderr)

    # 4) 로봇이 좌표를 안 보내면, 프론트 노출을 위해 수동 시뮬
    if SIMULATE_MOVES:
        simulate_route_motion(route_names, spot_map)

    # 5) 최종 목적지 확정(텔레포트/커밋) — 서버 상태머신 트리거
    final_name = route_names[-1]
    mark_spot_by_name(final_name)

    print("[DONE] 시나리오 완료")

if __name__ == "__main__":
    main()
