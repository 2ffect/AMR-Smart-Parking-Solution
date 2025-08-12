# test_post.py  (detect + robot move 연동 버전)
import os, time, json, requests, sys

# ===== 설정 =====
BASE_URL   = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
DELAY_MS   = int(os.getenv("DELAY_MS", "1000"))     # 웨이포인트 간 지연(ms)
TIMEOUT_S  = float(os.getenv("TIMEOUT_S", "5"))
COMMIT     = os.getenv("COMMIT", "1") == "1"       # 각 지점 진입 시 /robot/mark-spot 호출 여부
CAR_NUMBER = os.getenv("CAR_NUMBER", "123가4567")
PLAN_KEY   = os.getenv("PLAN_KEY",  "entry_line1")

# manual_plans.py의 해당 plan_key의 path_codes와 동일하게 맞춰주세요
# 예: entry_line1: ["ENTRY","A1","A2","B2"]
# B2
ROUTE_RAW  = os.getenv("ROUTE", '["ENTRY","A1", "A2", "B2"]')
# B1
# ROUTE_RAW  = os.getenv("ROUTE", '["ENTRY","A1","B1"]')
# B3
# ROUTE_RAW  = os.getenv("ROUTE", '["ENTRY","A1", "A2", "A3", "B3"]')
# C2
# ROUTE_RAW  = os.getenv("ROUTE", '["ENTRY","A1", "A2", "B2", "C2"]')

# ===== 엔드포인트 =====
DETECT_URL = f"{BASE_URL}/parking/detect"
MAP_URL    = f"{BASE_URL}/robot/map"
POS_URL    = f"{BASE_URL}/robot/position"
MARK_URL   = f"{BASE_URL}/robot/mark-spot"

session = requests.Session()

def parse_route(raw: str):
    # JSON 배열 우선, 실패하면 CSV
    try:
        arr = json.loads(raw)
        if isinstance(arr, list) and all(isinstance(x, str) for x in arr):
            return arr
    except Exception:
        pass
    return [s.strip() for s in raw.split(",") if s.strip()]

def fetch_map():
    try:
        r = session.get(MAP_URL, timeout=TIMEOUT_S)
        r.raise_for_status()
        data = r.json()  # {"A1":[x,y], ...}
        return {code: (int(xy[0]), int(xy[1])) for code, xy in data.items()}
    except Exception as e:
        print(f"[ERR] /robot/map 실패: {e}", file=sys.stderr)
        return {}

def post_pos(code, x, y):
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
        print(f"[ERR] position 실패 {code}: {e}", file=sys.stderr)
        return None

def mark_spot(code):
    try:
        res = session.post(MARK_URL, json={"spot_code": code}, timeout=TIMEOUT_S)
        try:
            body = res.json()
        except Exception:
            body = {"raw": res.text}
        print(f"[COMMIT] {code:<6} -> {res.status_code} {json.dumps(body, ensure_ascii=False)}")
        return res.status_code
    except Exception as e:
        print(f"[ERR] mark-spot 실패 {code}: {e}", file=sys.stderr)
        return None

def run_route(route, spot_map):
    # 좌표 없는 코드 스킵 알림
    missing = [c for c in route if c not in spot_map]
    if missing:
        print(f"[WARN] DB 좌표 없는 코드 스킵: {missing}", file=sys.stderr)

    for code in route:
        if code not in spot_map:
            continue
        x, y = spot_map[code]
        post_pos(code, x, y)
        if COMMIT:
            mark_spot(code)
        time.sleep(DELAY_MS / 1000.0)

def main():
    print(f"[TEST] BASE={BASE_URL} CAR={CAR_NUMBER} PLAN={PLAN_KEY} COMMIT={int(COMMIT)}")
    route = parse_route(ROUTE_RAW)

    # 1) 입차 요청 (detect)
    payload = {"car_number": CAR_NUMBER, "plan_key": PLAN_KEY}
    print(f"[DETECT] POST {DETECT_URL} {payload}")
    res = session.post(DETECT_URL, json=payload, timeout=TIMEOUT_S)
    try:
        print(f"[DETECT] {res.status_code} {res.json()}")
    except Exception:
        print(f"[DETECT] {res.status_code} {res.text}")

    if res.status_code >= 400:
        print("[ABORT] detect 실패로 주행을 중단합니다.", file=sys.stderr)
        return

    # 2) 지도 좌표 로드
    spot_map = fetch_map()
    if not spot_map:
        print("[ABORT] /robot/map 실패로 주행을 중단합니다.", file=sys.stderr)
        return

    if not route:
        print("[ABORT] ROUTE가 비어 있습니다. env ROUTE를 확인하세요.", file=sys.stderr)
        return

    # 3) 로봇 주행(좌표 전송 + 선택적 DB 커밋)
    print("[RUN ] route ->", route)
    run_route(route, spot_map)
    print("[DONE] 테스트 완료")

if __name__ == "__main__":
    main()
