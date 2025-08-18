# move_test.py  (이동 키 기반 호출 + 선택적 부드러운 좌표 주행 + 웨이포인트 커밋)
import os, time, json, sys, requests
from typing import Dict, List, Tuple

# ===== 설정 =====
BASE_URL    = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
TIMEOUT_S   = float(os.getenv("TIMEOUT_S", "5"))
CAR_NUMBER  = os.getenv("CAR_NUMBER", "14바3100")
PLAN_KEY    = os.getenv("PLAN_KEY",  "move_c3_to_c2")   # 예: move_c2_to_c3 / move_c3_to_c2

# 부드러운 주행(선택): 서버에 좌표만 보내서 시각화하고 싶을 때 사용
PER_HOP_SEC = float(os.getenv("PER_HOP_SEC", "3.0"))
FPS         = float(os.getenv("FPS", "15"))
SLEEP_FAIL  = float(os.getenv("SLEEP_FAIL", "0.15"))
DO_PLAY     = os.getenv("DO_PLAY", "1") == "1"          # 1이면 좌표 보간 전송, 0이면 이동 API 호출만

# 커밋 정책 (칸 단위 렌더 보장)
MARK_EACH   = os.getenv("MARK_EACH", "1") == "1"        # 각 웨이포인트 도착 시 마킹
MARK_START  = os.getenv("MARK_START", "1") == "1"       # 시작 칸도 즉시 마킹
MARK_FINAL  = os.getenv("MARK_FINAL", "1") == "1"       # 마지막 드롭 칸 재마킹
POST_PLAN_PAUSE = float(os.getenv("POST_PLAN_PAUSE", "0.2"))  # move-by-key 직후 짧은 대기

# 엔드포인트
SPOT_MAP_URL    = f"{BASE_URL}/robot/map"
MOVE_BY_KEY_URL = f"{BASE_URL}/parking/move-by-key"
MOVE_PLAN_SPEC  = f"{BASE_URL}/parking/plan-spec/move/{PLAN_KEY}"
POS_URL         = f"{BASE_URL}/robot/position"
MARK_URL        = f"{BASE_URL}/robot/mark-spot"

session = requests.Session()

# ===== HTTP 유틸 =====
def _retry(fn, *a, _tries=2, _sleep=SLEEP_FAIL, **k):
    for i in range(_tries):
        ok = fn(*a, **k)
        if ok:
            return True
        time.sleep(_sleep)
    return False

def fetch_map() -> Dict[str, Tuple[int,int]]:
    try:
        r = session.get(SPOT_MAP_URL, timeout=TIMEOUT_S)
        r.raise_for_status()
        data = r.json()
        return {code: (int(xy[0]), int(xy[1])) for code, xy in data.items()}
    except Exception as e:
        print(f"[ERR] /robot/map 실패: {e}", file=sys.stderr)
        return {}

def post_pos(code_hint: str, x: float, y: float) -> bool:
    try:
        res = session.post(POS_URL, json={"x": float(x), "y": float(y)}, timeout=TIMEOUT_S)
        return 200 <= res.status_code < 300
    except Exception as e:
        print(f"[ERR] position 실패 {code_hint}: {e}", file=sys.stderr)
        return False

def mark_spot(code: str) -> bool:
    if not code or code in ("ENTRY", "EXIT"):
        return True  # 시각화 대상 아님
    try:
        res = session.post(MARK_URL, json={"spot_code": code}, timeout=TIMEOUT_S)
        print(f"[COMMIT] {code:<6} -> {res.status_code} {res.text[:120]}")
        return 200 <= res.status_code < 300
    except Exception as e:
        print(f"[ERR] mark-spot 실패 {code}: {e}", file=sys.stderr)
        return False

# ===== 보간 주행 =====
def move_smooth_segment(xy_from, xy_to, code_to):
    x0, y0 = float(xy_from[0]), float(xy_from[1])
    x1, y1 = float(xy_to[0]), float(xy_to[1])
    frames = max(1, int(PER_HOP_SEC * FPS))
    dt = PER_HOP_SEC / frames

    for i in range(1, frames + 1):
        t = i / frames
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        _retry(post_pos, code_to, x, y)
        time.sleep(dt)

    # 스냅
    _retry(post_pos, code_to, x1, y1)

def play_paths(paths: Dict[str, List[Dict[str,int]]], spot_map: Dict[str, Tuple[int,int]]):
    # paths: {"approach":[{x,y,spot_code},...], "move":[...], "return":[...]}
    seqs = [("approach","approach"), ("move","move"), ("return","return")]

    # 시작 칸 표시 (있으면)
    if MARK_START:
        for _, k in seqs:
            arr = paths.get(k) or []
            if arr:
                _retry(mark_spot, arr[0].get("spot_code"))
                break

    for _, k in seqs:
        arr = paths.get(k) or []
        for i in range(len(arr)-1):
            a, b = arr[i], arr[i+1]
            a_code, b_code = a.get("spot_code"), b.get("spot_code")
            if a_code not in spot_map or b_code not in spot_map:
                print(f"[SKIP] 좌표 없음: {a_code}→{b_code}")
                continue
            print(f"[MOVE] {a_code} → {b_code} (≈{PER_HOP_SEC:.1f}s, {int(FPS)} FPS)")
            move_smooth_segment(spot_map[a_code], spot_map[b_code], b_code)

            # 웨이포인트 도착마다 확정 커밋 → 프론트가 즉시 갱신
            if MARK_EACH:
                _retry(mark_spot, b_code)

def main():
    print(f"[TEST] BASE={BASE_URL} CAR={CAR_NUMBER} PLAN={PLAN_KEY} "
          f"PER_HOP_SEC={PER_HOP_SEC}s FPS={int(FPS)} DO_PLAY={int(DO_PLAY)} "
          f"MARK_EACH={int(MARK_EACH)} MARK_START={int(MARK_START)} MARK_FINAL={int(MARK_FINAL)}")

    # 1) 서버에 이동 키 플랜 생성
    payload = {"car_number": CAR_NUMBER, "plan_key": PLAN_KEY}
    try:
        print(f"[MOVE] POST {MOVE_BY_KEY_URL} {payload}")
        r = session.post(MOVE_BY_KEY_URL, json=payload, timeout=TIMEOUT_S)
        print(f"[MOVE] {r.status_code} {r.text[:200]}")
        if not (200 <= r.status_code < 300):
            return
    except Exception as e:
        print(f"[ABORT] move-by-key 요청 실패: {e}", file=sys.stderr)
        return

    # 서버가 ACTIVE_CARRIES/소켓 브로드캐스트를 세팅할 아주 짧은 시간
    if POST_PLAN_PAUSE > 0:
        time.sleep(POST_PLAN_PAUSE)

    # 2) (선택) 좌표 보간 주행
    if not DO_PLAY:
        print("[DONE] 이동 플랜만 생성(좌표 전송 생략)")
        return

    # 플랜 스펙 조회
    spec = {}
    try:
        s = session.get(MOVE_PLAN_SPEC, timeout=TIMEOUT_S)
        if 200 <= s.status_code < 300:
            spec = s.json()
    except Exception:
        pass

    approach = spec.get("approach_codes") or []
    move     = spec.get("move_codes") or []
    ret      = spec.get("return_codes") or []

    spot_map = fetch_map()
    if not spot_map:
        print("[ABORT] /robot/map 실패", file=sys.stderr)
        return

    def wc(codes):
        return [{"x": int(xy[0]), "y": int(xy[1]), "spot_code": code}
                for code in codes
                for xy in [spot_map.get(code)] if xy is not None]

    paths = {
        "approach": wc(approach),
        "move": wc(move),
        "return": wc(ret),
    }
    print("[RUN ]", {k: [p["spot_code"] for p in v] for k, v in paths.items()})
    play_paths(paths, spot_map)

    # 최종 목적지는 return 끝(있으면) 아니면 move 끝
    final_spot = (ret[-1] if ret else (move[-1] if move else None))
    if MARK_FINAL and final_spot:
        _retry(mark_spot, final_spot)

    print("[DONE] 이동 시나리오 완료")

if __name__ == "__main__":
    main()
