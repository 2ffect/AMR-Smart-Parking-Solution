# algo/manual_plans.py
"""
- key로 식별 (예: "entry_line1", "exit_line1")
- 스팟 코드는 DB의 ParkingSpot.spot_code 와 일치해야 함

입차 규칙
1) 지정 주차칸을 배정(target_spot) (DB/로깅 로직은 기존과 동일)
2) 로봇: ENTRY에서 PICK → path_codes를 따라 이동 → target_spot에서 DROP
3) 도착 즉시 로봇 위치를 target_spot으로 커밋

출차 규칙
1) 로봇: approach_codes를 따라 지정 주차칸으로 이동
2) 도착 즉시 로봇 위치 최신화(커밋) 후, 해당 칸에서 PICK → exit_codes 따라 EXIT로 이동 → DROP
3) DROP 후 return_to_entry_codes를 따라 ENTRY로 복귀, 도착 즉시 ENTRY로 로봇 위치 커밋
"""

MANUAL_ENTRY_PLANS = {
    # 예시: ENTRY -> A1 -> A2 -> B2 로 주차, 최종 주차칸 B2
    "entry_line1": {
        # 입차 시 배차 될 주차칸
        "target_spot": "B2",
        # 로봇이 경유할 경유지
        "path_codes": ["ENTRY", "A1", "A2", "B2"],
    },
}

MANUAL_EXIT_PLANS = {
    # 예시: (해당 차량이 B2에 있을 때) ENTRY -> A2 -> B2 로 접근, B2에서 픽업 후 B1 거쳐 EXIT로 이동, 이후 ENTRY로 복귀
    "exit_line1": {
        # 픽업할 주차칸(해당 차량의 칸)
        "from_spot": "B2",  
        # 로봇 현재 위치 -> 픽업 주차칸 경로
        "approach_codes": ["B2"],
        # 픽업 주차칸 -> 출차지 경로
        "exit_codes": ["B2", "B1", "C1", "EXIT"],
        # 출차지 -> 입차까지 경로
        "return_to_entry_codes": ["EXIT", "C1", "B1", "A1", "ENTRY"],
    },
}