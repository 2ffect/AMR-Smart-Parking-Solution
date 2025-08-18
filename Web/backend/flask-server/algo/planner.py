# algo/planner.py
## 주차/출차 알고리즘 모듈파일 - 김재희 (무단 수정 금지)

from typing import Dict, List, Optional
from models import ParkingSpot

def _id_by_code() -> Dict[str, int]:
    return {s.spot_code: s.id for s in ParkingSpot.query.all() if s.spot_code}

def codes_to_ids_or_none(codes: List[str]) -> Optional[List[int]]:
    if not codes:
        return None
    m = _id_by_code()
    try:
        return [m[c] for c in codes]
    except KeyError:
        return None

def build_entry_steps_hardcoded(car_number: str, path_codes: List[str]) -> Optional[List[Dict]]:
    """ENTRY에서 시작해서 path_codes를 따라 이동하여 마지막 스팟에 DROP.
    반환 스텝은 PICK → MOVE → DROP 순. (기존 steps 포맷 유지)
    """
    ids = codes_to_ids_or_none(path_codes)
    if not ids or len(ids) < 2:
        return None
    start_id, goal_id = ids[0], ids[-1]
    steps: List[Dict] = []
    steps.append({"type": "pick", "spot": start_id, "spot_code": path_codes[0], "car": car_number})
    steps.append({"type": "move", "path": ids})
    steps.append({"type": "drop", "spot": goal_id, "spot_code": path_codes[-1], "car": car_number})
    return steps

def build_exit_steps_hardcoded(car_number: str, approach: List[str], exit_path: List[str], return_to_entry: List[str]) -> Optional[List[Dict]]:
    """
    출차: 접근 → 픽업 → EXIT 이동 → DROP → ENTRY 복귀.
    - approach: (로봇 현재위치 가정) -> 차량 주차칸 도달 경로(마지막 원소가 픽업 스팟)
    - exit_path: 차량 주차칸 -> ... -> EXIT
    - return_to_entry: EXIT -> ... -> ENTRY
    """
    app_ids = codes_to_ids_or_none(approach)
    ex_ids = codes_to_ids_or_none(exit_path)
    ret_ids = codes_to_ids_or_none(return_to_entry)
    if not app_ids or not ex_ids or not ret_ids:
        return None

    # 안전성: exit_path의 첫 코드가 approach 마지막(=픽업칸)과 동일해야 함
    steps: List[Dict] = []

    # 접근 MOVE
    steps.append({"type": "move", "path": app_ids})

    # 픽업 (approach 마지막 지점)
    pick_spot_id = app_ids[-1]
    pick_spot_code = approach[-1]
    steps.append({"type": "pick", "spot": pick_spot_id, "spot_code": pick_spot_code, "car": car_number})

    # EXIT로 MOVE
    steps.append({"type": "move", "path": ex_ids})

    # EXIT에서 DROP
    drop_spot_id = ex_ids[-1]
    drop_spot_code = exit_path[-1]
    steps.append({"type": "drop", "spot": drop_spot_id, "spot_code": drop_spot_code, "car": car_number})

    # ENTRY로 복귀 MOVE (빈 로봇 이동)
    steps.append({"type": "move", "path": ret_ids})

    return steps

# 수동 이동 스텝 빌더
def build_move_steps_hardcoded(car_number: str, approach: List[str], move_path: List[str], return_path: Optional[List[str]] = None) -> Optional[List[Dict]]:
    """이동: 접근 → 픽업 → 이동 → 드롭 → (옵션) 복귀."""
    app_ids = codes_to_ids_or_none(approach)
    mv_ids = codes_to_ids_or_none(move_path)
    if not app_ids or not mv_ids or len(mv_ids) < 2:
        return None

    steps: List[Dict] = []
    steps.append({"type": "move", "path": app_ids})

    pick_spot_id = app_ids[-1]
    pick_spot_code = approach[-1]
    steps.append({"type": "pick", "spot": pick_spot_id, "spot_code": pick_spot_code, "car": car_number})

    steps.append({"type": "move", "path": mv_ids})

    drop_spot_id = mv_ids[-1]
    drop_spot_code = move_path[-1]
    steps.append({"type": "drop", "spot": drop_spot_id, "spot_code": drop_spot_code, "car": car_number})

    # (옵션) 복귀 MOVE
    if return_path:
        ret_ids = codes_to_ids_or_none(return_path)
        if ret_ids:
            steps.append({"type": "move", "path": ret_ids})

    return steps