"""
3x4 주차장 입차/출차 하드코딩 - 오프라인 시연용
실제 데모에서 확실하게 작동하는 시나리오 기반 코드
"""

from typing import Dict, List, Tuple, Optional

# ========== 설정 ==========
GRID_SIZE = (3, 4)
ENTRY_POINT = (0, 0)      # 입구
ENTRY_PATH = (0, 1)       # 입차 필수 경로 (주차 불가)
CAMERA_POINT = (1, 0)     # 카메라 위치 (통행 불가)
EXIT_PATH = (2, 1)        # 출차 필수 경로 (주차 불가)
EXIT_POINT = (2, 0)       # 출구

# 실제 주차 가능한 공간 (7개) - 우선순위 순서대로 정렬
PARKING_PRIORITY = [
    (2, 3),  # 1순위: 가장 안쪽 아래
    (1, 3),  # 2순위: 가장 안쪽 중간
    (2, 2),  # 3순위: 중간열 아래
    (1, 2),  # 4순위: 중간열 중간
    (0, 3),  # 5순위: 가장 안쪽 위
    (0, 2),  # 6순위: 중간열 위
    (1, 1),  # 7순위: 가장 가까운 곳
]

# 전역 주차장 상태
parking_grid = {}

# 하드코딩된 입차 경로 (차량별로 미리 정의)
ENTRY_PATHS = {
    1: [(0, 0), (0, 1), (1, 1), (1, 2), (1, 3), (2, 3)],  # 1번차 → (2,3)
    2: [(0, 0), (0, 1), (1, 1), (1, 2), (1, 3)],          # 2번차 → (1,3)
    3: [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2)],          # 3번차 → (2,2)
    4: [(0, 0), (0, 1), (1, 1), (1, 2)],                  # 4번차 → (1,2)
    5: [(0, 0), (0, 1), (0, 2), (0, 3)],                  # 5번차 → (0,3)
    6: [(0, 0), (0, 1), (0, 2)],                          # 6번차 → (0,2)
    7: [(0, 0), (0, 1), (1, 1)],                          # 7번차 → (1,1)
}

# 하드코딩된 직접 출차 경로 (위치별로 미리 정의)
EXIT_PATHS = {
    (2, 3): [(2, 3), (2, 2), (2, 1), (2, 0)],            # 2행은 직진
    (2, 2): [(2, 2), (2, 1), (2, 0)],                    
    (1, 3): [(1, 3), (2, 3), (2, 2), (2, 1), (2, 0)],    # 1행은 아래로 이동 후 직진
    (1, 2): [(1, 2), (2, 2), (2, 1), (2, 0)],
    (1, 1): [(1, 1), (2, 1), (2, 0)],
    (0, 3): [(0, 3), (1, 3), (2, 3), (2, 2), (2, 1), (2, 0)],  # 0행은 복잡
    (0, 2): [(0, 2), (1, 2), (2, 2), (2, 1), (2, 0)],
}

# 블로킹 시나리오 (특정 차량이 다른 차량을 막는 경우)
BLOCKING_SCENARIOS = {
    # (출차 차량 위치, 블로킹 차량 위치): 재배치 계획
    ((0, 3), (0, 2)): {
        'blocking_cars': [(0, 2)],
        'temp_positions': [(1, 1)],
        'reposition_paths': [
            [(0, 2), (0, 1), (1, 1)]  # (0,2) 차량을 (1,1)로 이동
        ]
    },
    ((0, 3), (1, 3)): {
        'blocking_cars': [(1, 3)],
        'temp_positions': [(1, 1)],
        'reposition_paths': [
            [(1, 3), (1, 2), (1, 1)]  # (1,3) 차량을 (1,1)로 이동
        ]
    }
}

def process_entry(vehicle_id: str) -> Dict:
    """
    하드코딩된 입차 처리
    차량 번호에 따라 미리 정의된 위치와 경로 반환
    """
    global parking_grid
    
    # 차량 번호에서 순서 추출 (CAR_001 → 1)
    try:
        if isinstance(vehicle_id, str) and "CAR_" in vehicle_id:
            order = int(vehicle_id.split("_")[1])
        else:
            order = int(vehicle_id)
    except:
        order = len(parking_grid) + 1
    
    # 7대까지만 주차 가능
    if order > 7 or len(parking_grid) >= 7:
        return {
            'success': False,
            'vehicle_id': vehicle_id,
            'parking_position': None,
            'path': [],
            'moves': 0,
            'message': '주차장이 만차입니다'
        }
    
    # 우선순위에 따른 주차 위치 선택
    for position in PARKING_PRIORITY:
        if position not in parking_grid.values():
            # 해당 순서의 경로 가져오기
            if order in ENTRY_PATHS:
                path = ENTRY_PATHS[order]
                parking_position = path[-1]
            else:
                # 기본 경로 (가장 가까운 빈 자리)
                parking_position = position
                path = generate_simple_path(ENTRY_POINT, parking_position, "entry")
            
            # 주차장 상태 업데이트
            parking_grid[vehicle_id] = parking_position
            
            return {
                'success': True,
                'vehicle_id': vehicle_id,
                'parking_position': parking_position,
                'path': path,
                'moves': len(path) - 1,
                'message': f'{vehicle_id}를 {parking_position}에 주차'
            }
    
    return {
        'success': False,
        'vehicle_id': vehicle_id,
        'parking_position': None,
        'path': [],
        'moves': 0,
        'message': '주차 불가'
    }

def process_exit(vehicle_id: str) -> Dict:
    """
    하드코딩된 출차 처리
    직접 출차 또는 미리 정의된 재배치 시나리오 실행
    """
    global parking_grid
    
    # 차량 위치 찾기
    target_pos = None
    for vid, pos in parking_grid.items():
        if vid == vehicle_id:
            target_pos = pos
            break
    
    if target_pos is None:
        return {
            'success': False,
            'vehicle_id': vehicle_id,
            'exit_type': 'error',
            'total_moves': 0,
            'steps': [],
            'message': f'{vehicle_id}를 찾을 수 없습니다'
        }
    
    # 블로킹 체크 (간단한 규칙 기반)
    blocking_cars = check_blocking(target_pos)
    
    if not blocking_cars:
        # 직접 출차 가능
        if target_pos in EXIT_PATHS:
            path = EXIT_PATHS[target_pos]
        else:
            path = generate_simple_path(target_pos, EXIT_POINT, "exit")
        
        # 주차장에서 제거
        del parking_grid[vehicle_id]
        
        return {
            'success': True,
            'vehicle_id': vehicle_id,
            'exit_type': 'direct',
            'total_moves': len(path) - 1,
            'steps': [{
                'action': 'exit',
                'vehicle_id': vehicle_id,
                'from': target_pos,
                'to': EXIT_POINT,
                'path': path
            }],
            'message': f'{vehicle_id} 직접 출차'
        }
    
    # 블로킹 차량 재배치 필요
    steps = []
    total_moves = 0
    
    # 간단한 재배치: 블로킹 차량을 가장 가까운 빈 자리로
    for blocker_id, blocker_pos in blocking_cars:
        # 빈 자리 찾기
        empty_spots = [p for p in PARKING_PRIORITY 
                      if p not in parking_grid.values() and p != target_pos]
        
        if empty_spots:
            temp_pos = empty_spots[0]  # 첫 번째 빈 자리
            
            # 재배치 경로
            repo_path = generate_simple_path(blocker_pos, temp_pos, "reposition")
            
            steps.append({
                'action': 'reposition',
                'vehicle_id': blocker_id,
                'from': blocker_pos,
                'to': temp_pos,
                'path': repo_path
            })
            
            # 위치 업데이트
            parking_grid[blocker_id] = temp_pos
            total_moves += len(repo_path) - 1
    
    # 목표 차량 출차
    if target_pos in EXIT_PATHS:
        exit_path = EXIT_PATHS[target_pos]
    else:
        exit_path = generate_simple_path(target_pos, EXIT_POINT, "exit")
    
    steps.append({
        'action': 'exit',
        'vehicle_id': vehicle_id,
        'from': target_pos,
        'to': EXIT_POINT,
        'path': exit_path
    })
    
    total_moves += len(exit_path) - 1
    
    # 주차장에서 제거
    del parking_grid[vehicle_id]
    
    return {
        'success': True,
        'vehicle_id': vehicle_id,
        'exit_type': 'complex',
        'total_moves': total_moves,
        'steps': steps,
        'message': f'재배치 후 {vehicle_id} 출차'
    }

def check_blocking(target_pos: Tuple[int, int]) -> List[Tuple[str, Tuple[int, int]]]:
    """
    간단한 블로킹 체크 (하드코딩 규칙)
    같은 행에서 출구 방향을 막는 차량 찾기
    """
    blocking = []
    target_row, target_col = target_pos
    
    for vid, pos in parking_grid.items():
        pos_row, pos_col = pos
        
        # 같은 행에서 출구 쪽에 있는 차량
        if pos_row == target_row and pos_col < target_col:
            blocking.append((vid, pos))
        
        # 2행으로 가는 길을 막는 차량 (1행에서 출차 시)
        elif target_row == 1 and pos_row == 2 and pos_col == target_col:
            blocking.append((vid, pos))
    
    return blocking

def generate_simple_path(start: Tuple[int, int], end: Tuple[int, int], 
                        path_type: str) -> List[Tuple[int, int]]:
    """
    간단한 경로 생성 (맨하탄 거리 기반)
    """
    path = [start]
    current = list(start)
    
    if path_type == "entry":
        # 입차: (0,0) → (0,1) → 목표
        if start == ENTRY_POINT:
            path.append(ENTRY_PATH)
            current = list(ENTRY_PATH)
        
        # 행 이동
        while current[0] != end[0]:
            current[0] += 1 if current[0] < end[0] else -1
            path.append(tuple(current))
        
        # 열 이동
        while current[1] != end[1]:
            current[1] += 1 if current[1] < end[1] else -1
            path.append(tuple(current))
    
    elif path_type == "exit":
        # 출차: 현재 → (2,1) → (2,0)
        # 먼저 2행으로 이동
        while current[0] != 2:
            current[0] += 1
            path.append(tuple(current))
        
        # (2,1)로 이동
        while current[1] != 1:
            current[1] -= 1
            path.append(tuple(current))
        
        # 출구로
        if tuple(current) == EXIT_PATH:
            path.append(EXIT_POINT)
    
    else:  # reposition
        # 단순 이동
        while current[0] != end[0]:
            current[0] += 1 if current[0] < end[0] else -1
            path.append(tuple(current))
        
        while current[1] != end[1]:
            current[1] += 1 if current[1] < end[1] else -1
            path.append(tuple(current))
    
    return path

def get_parking_status() -> Dict:
    """현재 주차장 상태 반환"""
    return {
        'total_spaces': 7,
        'occupied': len(parking_grid),
        'available': 7 - len(parking_grid),
        'vehicles': parking_grid.copy(),
        'occupancy_rate': round((len(parking_grid) / 7) * 100, 1)
    }

def reset_parking():
    """주차장 초기화"""
    global parking_grid
    parking_grid = {}
    return {'success': True, 'message': '주차장 초기화 완료'}

def visualize():
    """주차장 시각화"""
    print("\n=== 주차장 현황 ===")
    grid = [['   ' for _ in range(4)] for _ in range(3)]
    
    # 특수 위치
    grid[0][0] = ' IN'
    grid[0][1] = ' ↓ '
    grid[1][0] = 'CAM'
    grid[2][1] = ' ↓ '
    grid[2][0] = ' EX'
    
    # 주차된 차량
    for vid, pos in parking_grid.items():
        row, col = pos
        if len(vid) > 3:
            grid[row][col] = vid[-3:]
        else:
            grid[row][col] = f' {vid} '
    
    # 빈 공간
    for pos in PARKING_PRIORITY:
        row, col = pos
        if pos not in parking_grid.values() and grid[row][col] == '   ':
            grid[row][col] = ' □ '
    
    # 출력
    print("     0     1     2     3")
    for i, row in enumerate(grid):
        print(f" {i} | " + " | ".join(row) + " |")
    
    status = get_parking_status()
    print(f"\n점유율: {status['occupancy_rate']}% ({status['occupied']}/{status['total_spaces']})")

# ========== 데모 시나리오 ==========
def demo_scenario_1():
    """시나리오 1: 순차 입차 (4대)"""
    print("\n" + "="*60)
    print("📋 시나리오 1: 순차 입차")
    print("="*60)
    
    reset_parking()
    vehicles = ["CAR_001", "CAR_002", "CAR_003", "CAR_004"]
    
    for vid in vehicles:
        result = process_entry(vid)
        if result['success']:
            print(f"\n✅ {vid} 입차")
            print(f"   위치: {result['parking_position']}")
            print(f"   경로: {' → '.join(map(str, result['path']))}")
            print(f"   이동: {result['moves']}회")
    
    visualize()

def demo_scenario_2():
    """시나리오 2: 직접 출차"""
    print("\n" + "="*60)
    print("📋 시나리오 2: 직접 출차 (CAR_004)")
    print("="*60)
    
    result = process_exit("CAR_004")
    if result['success']:
        print(f"\n✅ {result['vehicle_id']} 출차 ({result['exit_type']})")
        for step in result['steps']:
            print(f"   경로: {' → '.join(map(str, step['path']))}")
            print(f"   이동: {len(step['path'])-1}회")
    
    visualize()

def demo_scenario_3():
    """시나리오 3: 복잡한 출차 (재배치 필요)"""
    print("\n" + "="*60)
    print("📋 시나리오 3: 복잡한 출차")
    print("="*60)
    
    # 설정: CAR_001이 막혀있는 상황
    reset_parking()
    parking_grid["CAR_A"] = (0, 3)  # 안쪽
    parking_grid["CAR_B"] = (0, 2)  # 블로킹
    parking_grid["CAR_C"] = (1, 1)
    
    visualize()
    
    print("\n🚗 CAR_A 출차 시도 (블로킹 예상)")
    result = process_exit("CAR_A")
    
    if result['success']:
        print(f"\n✅ 출차 성공 ({result['exit_type']})")
        print(f"   총 이동: {result['total_moves']}회")
        
        for i, step in enumerate(result['steps'], 1):
            action = "재배치" if step['action'] == 'reposition' else "출차"
            print(f"\n   단계{i}: {action} - {step['vehicle_id']}")
            print(f"   경로: {' → '.join(map(str, step['path']))}")
    
    visualize()

# ========== 메인 실행 ==========
if __name__ == "__main__":
    print("🚗 3x4 주차장 하드코딩 데모")
    print("="*60)
    
    # 시나리오 실행
    demo_scenario_1()  # 4대 입차
    demo_scenario_2()  # 직접 출차
    demo_scenario_3()  # 복잡한 출차
    
    print("\n" + "="*60)
    print("✅ 데모 완료!")