# robot_test.py
import os, time, json, requests, sys

BASE_URL  = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
ENDPOINT  = os.getenv("ENDPOINT", f"{BASE_URL}/robot/position")
MAP_URL   = os.getenv("MAP_URL", f"{BASE_URL}/robot/map")
DELAY_MS  = int(os.getenv("DELAY_MS", "800"))
TIMEOUT_S = float(os.getenv("TIMEOUT_S", "5"))
LOOPS     = int(os.getenv("LOOPS", "1"))

# 방문 루트(스팟 코드 기준) — 필요 시 자유롭게 조정
ROUTE = [
    "ENTRY",
    "A1", "A2", "A3",
    "B1", "B2", "B3",
    "C1", "C2", "C3",
    "B3", "A3", "A2", "B2", "A2", "A1", "A2", "B2", "C2", "C1",
    "EXIT",
]

session = requests.Session()

def fetch_map():
    try:
        res = session.get(MAP_URL, timeout=TIMEOUT_S)
        res.raise_for_status()
        data = res.json()  # {"A1":[0,1], ...}
        # 정수 튜플로 변환
        m = {code: (int(xy[0]), int(xy[1])) for code, xy in data.items()}
        if not m:
            print("[ERR] /robot/map 응답이 비어있습니다. DB의 x,y 채워져 있는지 확인하세요.", file=sys.stderr)
        return m
    except Exception as e:
        print(f"[ERR] /robot/map 호출 실패: {e}", file=sys.stderr)
        return {}

def post_pos(x: int, y: int):
    payload = {"x": x, "y": y}
    try:
        res = session.post(ENDPOINT, json=payload, timeout=TIMEOUT_S)
        try:
            body = res.json()
        except Exception:
            body = {"raw": res.text}
        print(f"[POST] {payload} -> {res.status_code} {json.dumps(body, ensure_ascii=False)}")
        return res.status_code
    except Exception as e:
        print(f"[ERR] request failed {payload}: {e}")
        return None

def main():
    print(f"[Robot_test] ENDPOINT={ENDPOINT} MAP_URL={MAP_URL} DELAY_MS={DELAY_MS} LOOPS={LOOPS}")

    spot_map = fetch_map()
    if not spot_map:
        print("[FATAL] 좌표 맵을 불러오지 못했습니다. 테스트를 종료합니다.", file=sys.stderr)
        return

    # 루트에 필요한 코드가 모두 있는지 점검
    missing = [code for code in ROUTE if code not in spot_map]
    if missing:
        print(f"[WARN] DB에 좌표가 없는 스팟 코드: {missing}", file=sys.stderr)
        print("       해당 코드는 스킵하고 진행합니다.")

    try:
        for loop in range(1, LOOPS + 1):
            print(f"[Loop {loop}/{LOOPS}]")
            for code in ROUTE:
                if code not in spot_map:
                    continue
                x, y = spot_map[code]
                print(f"[MOVE] {code} -> ({x},{y})")
                post_pos(x, y)
                time.sleep(DELAY_MS / 1000.0)
        print("[Robot_test] DONE")
    except KeyboardInterrupt:
        print("\n[robot_test] interrupted")

if __name__ == "__main__":
    main()
