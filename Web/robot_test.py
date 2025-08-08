# robot_test.py
import os, time, json, requests

BASE_URL  = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")
ENDPOINT  = os.getenv("ENDPOINT", f"{BASE_URL}/robot/position")
DELAY_MS  = int(os.getenv("DELAY_MS", "800"))
TIMEOUT_S = float(os.getenv("TIMEOUT_S", "5"))
LOOPS     = int(os.getenv("LOOPS", "1"))

# 백엔드 정의에 맞춤
SPOTS_INT = {
    "ENTRY": (0, 0),
    "A1": (0, 1), "A2": (0, 2), "A3": (0, 3),
    "B1": (1, 1), "B2": (1, 2), "B3": (1, 3),
    "C1": (2, 1), "C2": (2, 2), "C3": (2, 3),
    "EXIT": (2, 0),
}

# 방문 루트
ROUTE = [
    "ENTRY",
    "A1", "A2", "A3",
    "B1", "B2", "B3",
    "C1", "C2", "C3",
    "B3", "A3", "A2", "B2", "A2", "A1", "A2", "B2", "C2", "C1",
    "EXIT",
]

session = requests.Session()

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
    print(f"[Robot_test] ENDPOINT={ENDPOINT} DELAY_MS={DELAY_MS} LOOPS={LOOPS}")
    try:
        for loop in range(1, LOOPS + 1):
            print(f"[Loop {loop}/{LOOPS}]")
            for code in ROUTE:
                x, y = SPOTS_INT[code]
                print(f"[MOVE] {code} -> ({x},{y})")
                post_pos(x, y)
                time.sleep(DELAY_MS / 1000.0)
        print("[Robot_test] DONE")
    except KeyboardInterrupt:
        print("\n[robot_test] interrupted")

if __name__ == "__main__":
    main()
