# algo/manual_plans.py
"""
- key로 식별 (예: "entry_line1", "exit_line1")
- 스팟 코드는 DB의 ParkingSpot.spot_code 와 일치해야 함

입차 규칙
1) 지정 주차칸을 배정(target_spot)
2) 로봇: ENTRY에서 PICK → path_codes를 따라 이동 → target_spot에서 DROP
3) 도착 즉시 로봇 위치를 target_spot으로 커밋

출차 규칙
1) 로봇: approach_codes를 따라 지정 주차칸으로 이동
2) 도착 즉시 로봇 위치 최신화 후, 해당 칸에서 PICK → exit_codes 따라 EXIT로 이동 → DROP
3) DROP 후 return_to_entry_codes를 따라 ENTRY로 복귀
"""

MANUAL_ENTRY_PLANS = {
    "entry_line1": {
        "target_spot": "B2",
        "path_codes": ["ENTRY", "A1", "A2", "B2"],
    },
    "entry_b1": {
        "target_spot": "B1",
        "path_codes": ["ENTRY", "A1", "B1"],
    },
    "entry_b3": {
        "target_spot": "B3",
        "path_codes": ["ENTRY", "A1", "A2", "A3", "B3"],
    },
    "entry_c2": {
        "target_spot": "C2",
        "path_codes": ["ENTRY", "A1", "A2", "B2", "C2"],
    },
}

MANUAL_EXIT_PLANS = {
    "exit_line1": {
        "from_spot": "B2",
        "approach_codes": ["C3", "C2", "B2"],
        "exit_codes": ["B2", "C2", "C1", "EXIT"],
        "return_to_entry_codes": ["EXIT", "C1", "C2", "B2", "A2", "A1", "ENTRY"],
    },
}

MANUAL_MOVE_PLANS = {
    "move_c2_to_c3": {
        "from_code": "C2",
        "to_code":   "C3",
        "approach_codes": ["B2", "C2"],
        "move_codes":     ["C2", "C3"],
        "return_codes":   ["C3"],
    },
    "move_c3_to_c2": {
        "from_code": "C3",
        "to_code":   "C2",
        "approach_codes": ["C3"],
        "move_codes":     ["C3", "C2"],
        "return_codes":   ["C2", "B2", "A2", "A1", "ENTRY"],
    },
}

# 체인 출차 플랜: B2 출차 전에 C2 차량을 C3로 옮기고(B2로 복귀), 이후 B2 차량 출차
MANUAL_EXIT_PLANS["exit_b2_with_reloc_c2_to_c3"] = {
    "from_spot": "B2",
    "pre_move": {
        "from_code": "C2",
        "to_code": "C3",
        "approach_codes": ["B2", "C2"],
        "move_codes": ["C2", "C3"],
        "return_codes": ["C3", "C2", "B2"],
    },
    "approach_codes": ["B2"],
    "exit_codes": ["B2", "C2", "C1", "EXIT"],
    "return_to_entry_codes": ["EXIT", "C1", "C2", "B2", "A2", "A1", "ENTRY"],
}
