# robot_test.py
import os, time, json, requests, sys
from typing import Dict, List, Tuple, Optional

BASE_URL   = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
POS_URL    = os.getenv("ENDPOINT", f"{BASE_URL}/robot/position")
MAP_URL    = os.getenv("MAP_URL", f"{BASE_URL}/robot/map")
MARK_URL   = os.getenv("MARK_URL", f"{BASE_URL}/robot/mark-spot")
DELAY_MS   = int(os.getenv("DELAY_MS", "800"))
TIMEOUT_S  = float(os.getenv("TIMEOUT_S", "5"))
LOOPS      = int(os.getenv("LOOPS", "1"))
COMMIT     = os.getenv("COMMIT", "0") == "1"       # 각 지점 도달 시 /robot/mark-spot 호출
MODE       = os.getenv("MODE", "route")            # route | entry | exit
CAR_NUMBER = os.getenv("CAR_NUMBER")               # entry/exit 모드일 때만 의미
PLAN_KEY   = os.getenv("PLAN_KEY")                 # entry/exit 모드일 때만 의미

# 1) 단일 경로: ROUTE (JSON 배열 또는 CSV 문자열)
#    예: ROUTE='["ENTRY","A1","A2","B2","EXIT"]'  또는  ROUTE='ENTRY,A1,A2,B2,EXIT'
ROUTE_RAW = os.getenv("ROUTE", "")

# 2) 세그먼트 경로: SEGMENTS_JSON
#    예:
#    SEGMENTS_JSON='{"approach":["ENTRY","A2","B2"],"exit":["B2","B1","EXIT"],"return":["EXIT","C1","B1","A1","ENTRY"]}'
SEGMENTS_JSON = os.getenv("SEGMENTS_JSON", "")

session = requests.Session()

def fetch_map() -> Dict[str, Tuple[int,int]]:
    try:
        res = session.get(MAP_URL, timeout=TIMEOUT_S)
        res.raise_for_status()
        data = res.json()  # {"A1":[x,y], ...}
        m = {code: (int(xy[0]), int(xy[1])) for code, xy in data.items()}
        if not m:
            print("[ERR] /robot/map 응답이 비어있습니다. DB의 x,y가 채워졌는지 확인하세요.", file=sys.stderr)
        return m
    except Exception as e:
        print(f"[ERR] /robot/map 실패: {e}", file=sys.stderr)
        return {}

def post_position(code: str, x: int, y: int) -> Optional[int]:
    payload = {"x": x, "y": y}
    try:
        res = session.post(POS_URL, json=payload, timeout=TIMEOUT_S)
        try:
            body = res.json()
        except Exception:
            body = {"raw": res.text}
        print(f"[POS ] {code:<6} -> ({x},{y})  {res.status_code} {json.dumps(body, ensure_ascii=False)}")
        return res.status_code
    except Exception as e:
        print(f"[ERR ] position 실패 {code} {payload}: {e}")
        return None

def mark_spot(code: str) -> Optional[int]:
    try:
        res = session.post(MARK_URL, json={"spot_code": code}, timeout=TIMEOUT_S)
        try:
            body = res.json()
        except Exception:
            body = {"raw": res.text}
        print(f"[COMMIT] {code:<6} -> {res.status_code} {json.dumps(body, ensure_ascii=False)}")
        return res.status_code
    except Exception as e:
        print(f"[ERR ] mark-spot 실패 {code}: {e}")
        return None

def parse_route(raw: str) -> List[str]:
    if not raw:
        return []
    # JSON 배열 우선
    try:
        arr = json.loads(raw)
        if isinstance(arr, list) and all(isinstance(x, str) for x in arr):
            return arr
    except Exception:
        pass
    # CSV 폴백
    return [s.strip() for s in raw.split(",") if s.strip()]

def parse_segments(raw_json: str) -> Dict[str, List[str]]:
    if not raw_json:
        return {}
    try:
        obj = json.loads(raw_json)
        segs = {}
        for k in ("approach", "exit", "return"):
            v = obj.get(k, [])
            if isinstance(v, list):
                segs[k] = [str(x) for x in v]
        return segs
    except Exception as e:
        print(f"[WARN] SEGMENTS_JSON 파싱 실패: {e}", file=sys.stderr)
        return {}

def run_codes(spot_map: Dict[str, Tuple[int,int]], codes: List[str]):
    # 누락 코드 스킵
    missing = [c for c in codes if c not in spot_map]
    if missing:
        print(f"[WARN] DB 좌표 없는 코드 스킵: {missing}", file=sys.stderr)
    for code in codes:
        if code not in spot_map:
            continue
        x, y = spot_map[code]
        post_position(code, x, y)
        if COMMIT:
            mark_spot(code)
        time.sleep(DELAY_MS / 1000.0)

def call_entry_plan():
    """서버에 입차 플랜 트리거(경로는 테스트 스크립트에서 별도로 주행)"""
    if not CAR_NUMBER or not PLAN_KEY:
        print("[ERR] entry 모드에는 CAR_NUMBER, PLAN_KEY 환경변수가 필요합니다.", file=sys.stderr)
        return
    url = f"{BASE_URL}/parking/detect"
    payload = {"car_number": CAR_NUMBER, "plan_key": PLAN_KEY}
    try:
        res = session.post(url, json=payload, timeout=TIMEOUT_S)
        print(f"[ENTRY] POST {url} -> {res.status_code} {res.text}")
    except Exception as e:
        print(f"[ERR] entry 호출 실패: {e}", file=sys.stderr)

def call_exit_plan():
    """서버에 출차 플랜 트리거(경로는 테스트 스크립트에서 별도로 주행)"""
    if not CAR_NUMBER or not PLAN_KEY:
        print("[ERR] exit 모드에는 CAR_NUMBER, PLAN_KEY 환경변수가 필요합니다.", file=sys.stderr)
        return
    url = f"{BASE_URL}/parking/exit"
    payload = {"car_number": CAR_NUMBER, "plan_key": PLAN_KEY}
    try:
        res = session.post(url, json=payload, timeout=TIMEOUT_S)
        print(f"[EXIT ] POST {url} -> {res.status_code} {res.text}")
    except Exception as e:
        print(f"[ERR] exit 호출 실패: {e}", file=sys.stderr)

def main():
    print(f"[robot_test] BASE={BASE_URL} DELAY_MS={DELAY_MS} LOOPS={LOOPS} MODE={MODE} COMMIT={int(COMMIT)}")

    spot_map = fetch_map()
    if not spot_map:
        print("[FATAL] 좌표 맵 불러오기 실패. 종료.", file=sys.stderr)
        return

    segments = parse_segments(SEGMENTS_JSON)
    route = parse_route(ROUTE_RAW)

    if MODE == "entry":
        call_entry_plan()
        # entry 테스트: ROUTE_RAW 로 path_codes를 넣어 주행
        if not route:
            print("[WARN] entry 모드: ROUTE가 비어있습니다. (manual_plans의 path_codes를 ROUTE로 전달하세요)", file=sys.stderr)
        for i in range(1, LOOPS + 1):
            print(f"[Loop {i}/{LOOPS}] entry-path")
            run_codes(spot_map, route)

    elif MODE == "exit":
        call_exit_plan()
        # exit 테스트: SEGMENTS_JSON(approach/exit/return) 순차 주행
        if not segments:
            print('[WARN] exit 모드: SEGMENTS_JSON이 비어있습니다. 예: {"approach":["ENTRY","A2","B2"],"exit":["B2","B1","EXIT"],"return":["EXIT","C1","B1","A1","ENTRY"]}', file=sys.stderr)
        for i in range(1, LOOPS + 1):
            print(f"[Loop {i}/{LOOPS}] exit-approach")
            run_codes(spot_map, segments.get("approach", []))
            print(f"[Loop {i}/{LOOPS}] exit-path")
            run_codes(spot_map, segments.get("exit", []))
            print(f"[Loop {i}/{LOOPS}] exit-return")
            run_codes(spot_map, segments.get("return", []))

    else:  # MODE == "route"
        if not route:
            print("[WARN] route 모드: ROUTE가 비어있습니다.", file=sys.stderr)
        for i in range(1, LOOPS + 1):
            print(f"[Loop {i}/{LOOPS}] route")
            run_codes(spot_map, route)

    print("[robot_test] DONE")

if __name__ == "__main__":
    main()
