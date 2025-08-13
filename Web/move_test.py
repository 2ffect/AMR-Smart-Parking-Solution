# # move_test.py  (하드코딩 spot_code 버전)
# import requests
# import json

# # --- 하드코딩 값 ---
# BASE_URL    = "http://i13a207.p.ssafy.io:8000"
# CAR_NUMBER  = "35누4593"
# FROM_CODE   = "C3"  # 시작 주차면 코드
# TGT_CODE    = "C2"  # 이동 대상 주차면 코드
# TIMEOUT_S   = 5
# # -------------------

# SPOTS_URL = f"{BASE_URL}/parking/api/spots"
# MOVE_URL  = f"{BASE_URL}/parking/move"

# def fetch_spots():
#     r = requests.get(SPOTS_URL, timeout=TIMEOUT_S)
#     r.raise_for_status()
#     return r.json()  # [{id, spot_code, occupied, ...}, ...]

# def code_to_id(spots, code):
#     code = code.upper()
#     for s in spots:
#         if s.get("spot_code", "").upper() == code:
#             return int(s["id"])
#     return None

# def main():
#     spots = fetch_spots()
#     from_id = code_to_id(spots, FROM_CODE)
#     tgt_id  = code_to_id(spots, TGT_CODE)

#     if from_id is None or tgt_id is None:
#         print(f"[ABORT] 코드 변환 실패: FROM={FROM_CODE}({from_id}), TO={TGT_CODE}({tgt_id})")
#         return

#     payload = {
#         "car_number": CAR_NUMBER,
#         "current_spot": from_id,
#         "target_spot": tgt_id
#     }
#     print(f"[REQ] {FROM_CODE}({from_id}) → {TGT_CODE}({tgt_id}) 이동 요청")
#     r = requests.post(MOVE_URL, json=payload, timeout=TIMEOUT_S)
#     try:
#         print(f"[RES] {r.status_code} {json.dumps(r.json(), ensure_ascii=False)}")
#     except Exception:
#         print(f"[RES] {r.status_code} {r.text}")

# if __name__ == "__main__":
#     main()

import os, requests, json

BASE = os.getenv("BASE_URL", "http://i13a207.p.ssafy.io:8000")

def move(car_number: str, cur_id: int, tgt_id: int):
    url = f"{BASE}/parking/move"
    payload = {"car_number": car_number, "current_spot": cur_id, "target_spot": tgt_id}
    r = requests.post(url, json=payload, timeout=10)
    try:
        body = r.json()
    except Exception:
        body = {"raw": r.text}
    print(f"[REQ] {car_number} {cur_id}→{tgt_id}")
    print(f"[RES] {r.status_code} {json.dumps(body, ensure_ascii=False)}")

if __name__ == "__main__":
    move("34누4593", 9, 8)  # C3(id=9) -> C2(id=8)