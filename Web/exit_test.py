# exit_test.py  (출차 시나리오: approach → PICK → exit → DROP(EXIT) → return)
import os, time, json, sys, requests
from typing import Dict, List, Tuple

BASE_URL   = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
TIMEOUT_S  = float(os.getenv("TIMEOUT_S", "5"))
# CAR_NUMBER = os.getenv("CAR_NUMBER", "123가4567")
# PLAN_KEY   = os.getenv("PLAN_KEY",  "exit_b2_with_reloc_c2_to_c3")  # 서버와 동일 키로 요청

CAR_NUMBER = os.getenv("CAR_NUMBER", "14바3100")
PLAN_KEY   = os.getenv("PLAN_KEY",  "exit_line1")  # 서버와 동일 키로 요청
# 이동 속성
PER_HOP_SEC = float(os.getenv("PER_HOP_SEC", "3.0"))  # 1칸 3초
FPS         = float(os.getenv("FPS", "15"))           # 15 fps
COMMIT_AT_WAYPOINT = os.getenv("COMMIT_AT_WAYPOINT", "1") == "1"

# ===== 경로 정의 (서버 플랜과 꼭 일치시켜 주세요) =====
# # 본 출차
# APPROACH_RAW = os.getenv("APPROACH", '["B2"]')
# EXIT_RAW     = os.getenv("EXIT_PATH", '["B2","C2","C1","EXIT"]')
# RETURN_RAW   = os.getenv("RETURN_PATH", '["EXIT","C1","C2","B2","A2","A1","ENTRY"]')

# # (옵션) 사전 이동: C2 -> C3 (B2에서 접근 후 C2 집고 C3에 둔 뒤 B2로 복귀)
# USE_PREMOVE  = os.getenv("USE_PREMOVE", "1") == "1"
# PM_APP_RAW   = os.getenv("PM_APPROACH", '["B2","C2"]')
# PM_MOVE_RAW  = os.getenv("PM_MOVE",     '["C2","C3"]')
# PM_RET_RAW   = os.getenv("PM_RETURN",   '["C3","C2","B2"]')

# 본 출차
APPROACH_RAW = os.getenv("APPROACH", '["B2", "C2"]')
EXIT_RAW     = os.getenv("EXIT_PATH", '["C2","C1","EXIT"]')
RETURN_RAW   = os.getenv("RETURN_PATH", '["EXIT","C1","C2","B2"]')


# ===== endpoints
EXIT_URL  = f"{BASE_URL}/parking/exit"
MAP_URL   = f"{BASE_URL}/robot/map"
POS_URL   = f"{BASE_URL}/robot/position"
MARK_URL  = f"{BASE_URL}/robot/mark-spot"

session = requests.Session()

def parse_list(raw: str) -> List[str]:
    try:
        arr = json.loads(raw)
        if isinstance(arr, list) and all(isinstance(x, str) for x in arr):
            return arr
    except Exception:
        pass
    return [s.strip() for s in raw.split(",") if s.strip()]

def fetch_map() -> Dict[str, Tuple[int,int]]:
    try:
        r = session.get(MAP_URL, timeout=TIMEOUT_S)
        r.raise_for_status()
        data = r.json()
        return {k:(int(v[0]), int(v[1])) for k,v in data.items()}
    except Exception as e:
        print(f"[ERR] /robot/map 실패: {e}", file=sys.stderr)
        return {}

def post_pos(x: float, y: float) -> None:
    try:
        session.post(POS_URL, json={"x": float(x), "y": float(y)}, timeout=TIMEOUT_S)
    except Exception:
        pass

def mark(code: str) -> None:
    if not COMMIT_AT_WAYPOINT: return
    try:
        res = session.post(MARK_URL, json={"spot_code": code}, timeout=TIMEOUT_S)
        print(f"[COMMIT] {code:<6} {res.status_code}")
    except Exception as e:
        print(f"[ERR] mark-spot 실패 {code}: {e}", file=sys.stderr)

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t

def move_segment(a_code: str, b_code: str, a_xy: Tuple[int,int], b_xy: Tuple[int,int], per_hop_sec: float, fps: float):
    ax, ay = float(a_xy[0]), float(a_xy[1])
    bx, by = float(b_xy[0]), float(b_xy[1])
    frames = max(1, int(per_hop_sec * fps))
    dt = per_hop_sec / frames
    for i in range(1, frames+1):
        t = i / frames
        post_pos(lerp(ax, bx, t), lerp(ay, by, t))
        time.sleep(dt)
    # 끝점 보정 + 커밋
    post_pos(bx, by); mark(b_code)

def run_path(route: List[str], spotmap: Dict[str, Tuple[int,int]]):
    miss = [c for c in route if c not in spotmap]
    if miss:
        print(f"[WARN] 좌표 없음 스킵: {miss}", file=sys.stderr)
    for i in range(len(route)-1):
        a, b = route[i], route[i+1]
        if a not in spotmap or b not in spotmap: continue
        print(f"[MOVE] {a} → {b}")
        move_segment(a, b, spotmap[a], spotmap[b], PER_HOP_SEC, FPS)

def main():
    # 0) 출차 API로 서버 상태 진입 (체인 플랜 포함)
    payload = {"car_number": CAR_NUMBER, "plan_key": PLAN_KEY}
    try:
        r = session.post(EXIT_URL, json=payload, timeout=TIMEOUT_S)
        print(f"[EXIT ] {r.status_code} {r.text[:160]}")
        if r.status_code >= 400:
            print("[WARN] 출차 API 실패. 그래도 좌표 전송은 진행합니다.", file=sys.stderr)
    except Exception as e:
        print(f"[WARN] 출차 API 예외: {e}", file=sys.stderr)

    # 1) 맵
    spotmap = fetch_map()
    if not spotmap:
        print("[ABORT] 맵 없음", file=sys.stderr); return

    # 2) 시나리오 실행
    # if USE_PREMOVE:
    #     pm_app  = parse_list(PM_APP_RAW)
    #     pm_move = parse_list(PM_MOVE_RAW)
    #     pm_ret  = parse_list(PM_RET_RAW)
    #     print("[PRE ] approach:", pm_app)
    #     run_path(pm_app, spotmap)     # 접근 → PICK 트리거(서버가 from_spot에서 픽업 처리)
    #     print("[PRE ] move    :", pm_move)
    #     run_path(pm_move, spotmap)    # 이동 → DROP 트리거
    #     print("[PRE ] return  :", pm_ret)
    #     run_path(pm_ret, spotmap)     # 복귀

    # approach = parse_list(APPROACH_RAW)
    # exit_p   = parse_list(EXIT_RAW)
    # ret_p    = parse_list(RETURN_RAW)

    # print("[EXIT] approach:", approach)
    # run_path(approach, spotmap)       # 접근 → from_spot 도달 시 서버가 PICK 처리
    # print("[EXIT] exit    :", exit_p)
    # run_path(exit_p, spotmap)         # EXIT 도달 시 서버가 DROP 처리(차량 삭제)
    # print("[EXIT] return  :", ret_p)
    # run_path(ret_p, spotmap)          # ENTRY 복귀

    # print("[DONE] 출차 시나리오 완료")

if __name__ == "__main__":
    main()
