# """
# 3x4 팔레트 리프트 주차장 - 통신 테스트용 핵심 API (제약사항 반영)

# 주차장 구조 및 제약사항:
# - (0,0): 입구 - 차량 진입점
# - (0,1): 입차 통로 - 통과만 가능, 주차 불가
# - (1,0): 카메라 위치 - 차량 통행 불가
# - (2,1): 출차 통로 - 통과만 가능, 주차 불가  
# - (2,0): 출구 - 차량 출발점

# 실제 주차 가능 공간: (0,2), (0,3), (1,1), (1,2), (1,3), (2,2), (2,3) - 총 7개
# """

# from typing import List, Tuple, Dict, Optional
# from collections import deque

# # ========== 설정 ==========
# GRID_SIZE = (3, 4)
# ENTRY_POINT = (0, 0)      # 입구
# ENTRY_PATH = (0, 1)       # 입차 필수 경로 (주차 불가)
# CAMERA_POINT = (1, 0)     # 카메라 위치 (통행 불가)
# EXIT_PATH = (2, 1)        # 출차 필수 경로 (주차 불가)
# EXIT_POINT = (2, 0)       # 출구

# # 실제 주차 가능한 공간 (7개)
# PARKING_SPACES = {(0, 2), (0, 3), (1, 1), (1, 2), (1, 3), (2, 2), (2, 3)}

# # 차량이 통행할 수 없는 위치
# BLOCKED_POSITIONS = {CAMERA_POINT}

# # 통과만 가능하고 주차 불가능한 위치
# TRANSIT_ONLY = {ENTRY_PATH, EXIT_PATH}

# # 전역 주차장 상태
# parking_grid = {}

# # ========== 핵심 유틸리티 함수 ==========

# def is_valid_position(pos: Tuple[int, int]) -> bool:
#     """위치가 유효한지 확인 (차량이 갈 수 있는 위치)"""
#     row, col = pos
#     if not (0 <= row < GRID_SIZE[0] and 0 <= col < GRID_SIZE[1]):
#         return False
#     if pos in BLOCKED_POSITIONS:  # 카메라 위치는 통행 불가
#         return False
#     return True

# def find_shortest_path(start: Tuple[int, int], end: Tuple[int, int], 
#                       occupied_positions: set = None) -> List[Tuple[int, int]]:
#     """
#     BFS를 이용한 최단 경로 찾기
#     입차/출차 제약사항을 고려한 경로 탐색
#     """
#     if occupied_positions is None:
#         occupied_positions = set()
    
#     if start == end:
#         return [start]
    
#     queue = deque([(start, [start])])
#     visited = {start}
#     directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
#     while queue:
#         current, path = queue.popleft()
        
#         for dr, dc in directions:
#             new_row, new_col = current[0] + dr, current[1] + dc
#             new_pos = (new_row, new_col)
            
#             # 유효한 위치인지 확인
#             if not is_valid_position(new_pos):
#                 continue
            
#             if new_pos in visited:
#                 continue
            
#             # 점유된 위치는 피함 (목적지와 통과 경로 제외)
#             if new_pos in occupied_positions and new_pos != end and new_pos not in TRANSIT_ONLY:
#                 continue
            
#             if new_pos == end:
#                 return path + [end]
            
#             visited.add(new_pos)
#             queue.append((new_pos, path + [new_pos]))
    
#     return []

# def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
#     """맨하탄 거리 계산"""
#     return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

# def calculate_entry_cost(spot: Tuple[int, int]) -> float:
#     """입차 비용 계산 - 입구에서 입차통로를 거쳐 주차위치까지"""
#     # 입차는 반드시 (0,0) → (0,1) → 주차위치 경로를 따름
#     print("spot" * 20)
#     print(spot)
#     if spot[0] == 0:  # 첫 번째 행의 경우
#         # (0,0) → (0,1) → (0,2) or (0,3)
#         return 1 + (spot[1] - 1)  # (0,1)까지 1 + 추가 이동
#     else:
#         # (0,0) → (0,1) → ... → 주차위치
#         occupied = set(parking_grid.keys())
#         # 입차통로를 거쳐서 가는 경로
#         path_through_entry = find_shortest_path(ENTRY_PATH, spot, occupied)
#         if path_through_entry:
#             return 1 + len(path_through_entry) - 1  # (0,0)→(0,1) 1회 + 나머지
#         else:
#             return float('inf')

# def calculate_exit_cost(spot: Tuple[int, int]) -> float:
#     """출차 비용 계산 - 주차위치에서 출차통로를 거쳐 출구까지"""
#     # 출차는 반드시 주차위치 → (2,1) → (2,0) 경로를 따름
#     if spot[0] == 2:  # 세 번째 행의 경우
#         # (2,2) or (2,3) → (2,1) → (2,0)
#         return (spot[1] - 1) + 1  # (2,1)까지 + 출구까지 1
#     else:
#         # 주차위치 → ... → (2,1) → (2,0)
#         path_to_exit_path = find_shortest_path(spot, EXIT_PATH, set())
#         if path_to_exit_path:
#             return len(path_to_exit_path) - 1 + 1  # (2,1)까지 + 출구까지 1
#         else:
#             return manhattan_distance(spot, EXIT_PATH) + 1

# # ========== 입차 API ==========

# def process_entry(vehicle_id: str) -> Dict:
#     """
#     차량 입차 처리 - 최적 위치 선택 및 경로 반환
#     입차는 반드시 (0,0) → (0,1) → 주차위치 순서로 진행
    
#     Args:
#         vehicle_id: 입차할 차량 번호
    
#     Returns:
#         {
#             'success': 성공 여부,
#             'vehicle_id': 차량 번호,
#             'parking_position': (row, col) 또는 None,
#             'path': [(row, col), ...] 이동 경로,
#             'moves': 이동 횟수,
#             'message': 상태 메시지
#         }
#     """
#     global parking_grid
    
#     # 사용 가능한 주차 공간 확인
#     available_spots = [pos for pos in PARKING_SPACES if pos not in parking_grid]
    
#     if not available_spots:
#         return {
#             'success': False,
#             'vehicle_id': vehicle_id,
#             'parking_position': None,
#             'path': [],
#             'moves': 0,
#             'message': '주차장이 만차입니다'
#         }
    
#     # 최적 위치 선택
#     best_spot = None
#     best_cost = float('inf')
#     best_path = []
    
#     for spot in available_spots:
#         # 입차 비용 계산
#         entry_cost = calculate_entry_cost(spot)
        
#         # 출차 비용 계산
#         exit_cost = calculate_exit_cost(spot)
        
#         # 깊이 페널티 (안쪽일수록 높음)
#         depth_penalty = spot[1] * 0.3
        
#         # 총 비용
#         total_cost = entry_cost * 0.5 + exit_cost * 0.4 + depth_penalty * 0.1
        
#         if total_cost < best_cost:
#             best_cost = total_cost
#             best_spot = spot
    
#     if best_spot:
#         # 실제 경로 생성: (0,0) → (0,1) → ... → best_spot
#         occupied = set(parking_grid.keys())
        
#         # 입구에서 입차통로까지
#         path_to_entry = [ENTRY_POINT, ENTRY_PATH]
        
#         # 입차통로에서 주차위치까지
#         if best_spot[0] == 0:  # 첫 번째 행
#             # 직접 이동
#             for col in range(2, best_spot[1] + 1):
#                 path_to_entry.append((0, col))
#         else:
#             # 입차통로에서 주차위치까지 최단 경로
#             path_from_entry = find_shortest_path(ENTRY_PATH, best_spot, occupied)
#             if path_from_entry and len(path_from_entry) > 1:
#                 path_to_entry.extend(path_from_entry[1:])  # 시작점 제외
        
#         best_path = path_to_entry
        
#         # 주차장 상태 업데이트
#         parking_grid[best_spot] = vehicle_id
        
#         return {
#             'success': True,
#             'vehicle_id': vehicle_id,
#             'parking_position': best_spot,
#             'path': best_path,
#             'moves': len(best_path) - 1,
#             'message': f'차량 {vehicle_id}를 위치 {best_spot}에 주차합니다'
#         }
#     else:
#         return {
#             'success': False,
#             'vehicle_id': vehicle_id,
#             'parking_position': None,
#             'path': [],
#             'moves': 0,
#             'message': '주차 가능한 위치를 찾을 수 없습니다'
#         }

# # ========== 출차 API ==========

# def find_blocking_vehicles_for_exit(target_pos: Tuple[int, int]) -> List[Tuple[int, int]]:
#     """
#     출차를 막고 있는 차량들 찾기
#     출차는 반드시 (2,1)을 거쳐야 하므로 이를 고려
#     """
#     global parking_grid
#     occupied = set(parking_grid.keys())
    
#     # 목표 위치에서 출차통로(2,1)까지 경로
#     path_to_exit_path = find_shortest_path(target_pos, EXIT_PATH, occupied - {target_pos})
    
#     # 출차통로에서 출구까지는 항상 가능 (2,1) → (2,0)
#     if path_to_exit_path:
#         # 전체 출차 경로 구성
#         full_exit_path = path_to_exit_path + [EXIT_POINT]
#         return []  # 직접 출차 가능
    
#     # 블로킹 차량 찾기
#     blocking = []
#     for pos in occupied:
#         if pos == target_pos:
#             continue
        
#         # 해당 차량을 제거했을 때 출차 가능한지 확인
#         temp_occupied = occupied - {pos, target_pos}
#         test_path = find_shortest_path(target_pos, EXIT_PATH, temp_occupied)
        
#         if test_path:
#             blocking.append(pos)
    
#     # 최소한의 차량만 선택
#     if blocking:
#         blocking.sort(key=lambda p: manhattan_distance(target_pos, p))
#         return blocking[:min(2, len(blocking))]  # 최대 2대만
    
#     return blocking

# def process_exit(vehicle_id: str) -> Dict:
#     """
#     차량 출차 처리 - 출차 경로 및 재배치 계획 반환
#     출차는 반드시 주차위치 → (2,1) → (2,0) 순서로 진행
    
#     Args:
#         vehicle_id: 출차할 차량 번호
    
#     Returns:
#         {
#             'success': 성공 여부,
#             'vehicle_id': 차량 번호,
#             'exit_type': 'direct' 또는 'complex',
#             'total_moves': 총 이동 횟수,
#             'steps': 단계별 실행 계획,
#             'message': 상태 메시지
#         }
#     """
#     global parking_grid
    
#     # 차량 위치 찾기
#     target_pos = None
#     for pos, car_id in parking_grid.items():
#         if car_id == vehicle_id:
#             target_pos = pos
#             break
    
#     if target_pos is None:
#         return {
#             'success': False,
#             'vehicle_id': vehicle_id,
#             'exit_type': 'error',
#             'total_moves': 0,
#             'steps': [],
#             'message': f'차량 {vehicle_id}를 찾을 수 없습니다'
#         }
    
#     # 직접 출차 가능 여부 확인
#     occupied = set(parking_grid.keys())
    
#     # 주차위치 → (2,1) 경로
#     path_to_exit_path = find_shortest_path(target_pos, EXIT_PATH, occupied - {target_pos})
    
#     if path_to_exit_path:
#         # (2,1) → (2,0) 추가
#         full_path = path_to_exit_path + [EXIT_POINT]
        
#         # 직접 출차 가능
#         parking_grid.pop(target_pos)
        
#         return {
#             'success': True,
#             'vehicle_id': vehicle_id,
#             'exit_type': 'direct',
#             'total_moves': len(full_path) - 1,
#             'steps': [{
#                 'action': 'exit',
#                 'vehicle_id': vehicle_id,
#                 'from': target_pos,
#                 'to': EXIT_POINT,
#                 'path': full_path
#             }],
#             'message': f'차량 {vehicle_id} 직접 출차 가능'
#         }
    
#     # 블로킹 차량 재배치 필요
#     blocking_vehicles = find_blocking_vehicles_for_exit(target_pos)
    
#     if not blocking_vehicles:
#         return {
#             'success': False,
#             'vehicle_id': vehicle_id,
#             'exit_type': 'error',
#             'total_moves': 0,
#             'steps': [],
#             'message': '출차 경로를 찾을 수 없습니다'
#         }
    
#     # 재배치 계획 수립
#     steps = []
#     total_moves = 0
#     temp_grid = parking_grid.copy()
    
#     # 블로킹 차량들 임시 이동
#     for blocker_pos in blocking_vehicles:
#         blocker_id = temp_grid[blocker_pos]
        
#         # 임시 위치 찾기 (출차 경로를 방해하지 않는 곳)
#         available = [pos for pos in PARKING_SPACES if pos not in temp_grid]
        
#         # 출차 경로에서 먼 곳 우선
#         if available:
#             # (2,1)과 목표 위치 사이를 피하는 위치 선택
#             temp_pos = max(available, key=lambda p: manhattan_distance(p, EXIT_PATH))
#         else:
#             continue  # 이동할 곳이 없으면 스킵
        
#         # 이동 경로 계산
#         path = find_shortest_path(blocker_pos, temp_pos, 
#                                 set(temp_grid.keys()) - {blocker_pos})
        
#         if path:
#             steps.append({
#                 'action': 'reposition',
#                 'vehicle_id': blocker_id,
#                 'from': blocker_pos,
#                 'to': temp_pos,
#                 'path': path
#             })
            
#             del temp_grid[blocker_pos]
#             temp_grid[temp_pos] = blocker_id
            
#             total_moves += len(path) - 1
    
#     # 목표 차량 출차
#     path_to_exit = find_shortest_path(target_pos, EXIT_PATH, 
#                                      set(temp_grid.keys()) - {target_pos})
    
#     if path_to_exit:
#         full_exit_path = path_to_exit + [EXIT_POINT]
        
#         steps.append({
#             'action': 'exit',
#             'vehicle_id': vehicle_id,
#             'from': target_pos,
#             'to': EXIT_POINT,
#             'path': full_exit_path
#         })
        
#         total_moves += len(full_exit_path) - 1
        
#         # 실제 주차장 상태 업데이트
#         parking_grid.pop(target_pos)
        
#         # 재배치된 차량들 위치 업데이트
#         for step in steps[:-1]:
#             if step['action'] == 'reposition':
#                 # 기존 위치에서 제거
#                 for pos, vid in list(parking_grid.items()):
#                     if vid == step['vehicle_id']:
#                         del parking_grid[pos]
#                         break
#                 # 새 위치에 추가
#                 parking_grid[step['to']] = step['vehicle_id']
    
#     return {
#         'success': True,
#         'vehicle_id': vehicle_id,
#         'exit_type': 'complex',
#         'total_moves': total_moves,
#         'steps': steps,
#         'message': f'차량 {len(blocking_vehicles)}대 재배치 후 {vehicle_id} 출차'
#     }

# # ========== 상태 조회 API ==========

# def get_parking_status() -> Dict:
#     """현재 주차장 상태 조회"""
#     global parking_grid
    
#     total = len(PARKING_SPACES)
#     occupied = len(parking_grid)
    
#     return {
#         'total_spaces': total,
#         'occupied': occupied,
#         'available': total - occupied,
#         'occupancy_rate': round((occupied / total) * 100, 1),
#         'vehicles': {str(pos): vid for pos, vid in parking_grid.items()}
#     }

# def reset_parking():
#     """주차장 초기화 (테스트용)"""
#     global parking_grid
#     parking_grid = {}
#     return {'success': True, 'message': '주차장이 초기화되었습니다'}

# def visualize_parking():
#     """주차장 상태 시각화"""
#     print("\n=== 주차장 현황 ===")
#     grid = [['   ' for _ in range(4)] for _ in range(3)]
    
#     # 특수 위치 표시
#     grid[0][0] = ' IN'  # 입구
#     grid[0][1] = ' ↓ '  # 입차 통로
#     grid[1][0] = 'CAM'  # 카메라
#     grid[2][1] = ' ↓ '  # 출차 통로
#     grid[2][0] = ' EX'  # 출구
    
#     # 주차된 차량 표시
#     for (row, col), vehicle_id in parking_grid.items():
#         if len(vehicle_id) > 3:
#             grid[row][col] = vehicle_id[-3:]
#         else:
#             grid[row][col] = vehicle_id
    
#     # 빈 주차공간 표시
#     for row, col in PARKING_SPACES:
#         if (row, col) not in parking_grid and grid[row][col] == '   ':
#             grid[row][col] = ' □ '
    
#     # 출력
#     print("     0     1     2     3")
#     print("   +" + "-----+" * 4)
#     for i, row in enumerate(grid):
#         print(f" {i} |", end="")
#         for cell in row:
#             print(f" {cell} |", end="")
#         print()
#         print("   +" + "-----+" * 4)

# # ========== 테스트 코드 ==========

# def test_communication():
#     """통신 테스트 시뮬레이션"""
#     print("=" * 60)
#     print("🚗 주차장 통신 API 테스트 (제약사항 반영)")
#     print("=" * 60)
#     print("\n제약사항:")
#     print("- 입차: (0,0) → (0,1) → 주차위치")
#     print("- 출차: 주차위치 → (2,1) → (2,0)")
#     print("- (1,0)은 카메라 위치로 통행 불가")
#     print("- (0,1)과 (2,1)은 통로로 주차 불가")
    
#     # 초기화
#     reset_parking()
#     visualize_parking()
    
#     # 테스트 1: 입차
#     print("\n[TEST 1] 순차 입차")
#     vehicles_to_enter = ["CAR_001", "CAR_002", "CAR_003", "CAR_004"]
    
#     for vehicle_id in vehicles_to_enter:
#         print(f"\n📥 입차 요청: {vehicle_id}")
#         result = process_entry(vehicle_id)
        
#         if result['success']:
#             print(f"✅ 성공")
#             print(f"   주차 위치: {result['parking_position']}")
#             print(f"   이동 경로: {' → '.join(map(str, result['path']))}")
#             print(f"   이동 횟수: {result['moves']}")
#         else:
#             print(f"❌ 실패: {result['message']}")
    
#     visualize_parking()
    
#     # 현재 상태
#     print("\n[STATUS] 현재 주차장 상태")
#     status = get_parking_status()
#     print(f"   점유율: {status['occupancy_rate']}% ({status['occupied']}/{status['total_spaces']})")
    
#     # 테스트 2: 간단한 출차
#     if "CAR_004" in parking_grid.values():
#         print("\n[TEST 2] 간단한 출차")
#         print(f"\n📤 출차 요청: CAR_004")
#         result = process_exit("CAR_004")
        
#         if result['success']:
#             print(f"✅ 성공 (유형: {result['exit_type']})")
#             print(f"   총 이동: {result['total_moves']}회")
#             for step in result['steps']:
#                 print(f"   - {step['vehicle_id']}: {step['from']} → {step['to']}")
#                 print(f"     경로: {' → '.join(map(str, step['path']))}")
    
#     # 테스트 3: 복잡한 출차 시나리오
#     print("\n[TEST 3] 복잡한 출차 시나리오 설정")
#     reset_parking()
    
#     # 블로킹 상황 만들기
#     parking_grid[(0, 3)] = "CAR_A"  # 가장 안쪽
#     parking_grid[(0, 2)] = "CAR_B"  # A를 블로킹
#     parking_grid[(1, 1)] = "CAR_C"
#     parking_grid[(2, 2)] = "CAR_D"
    
#     visualize_parking()
    
#     print(f"\n📤 복잡한 출차: CAR_A (블로킹 예상)")
#     result = process_exit("CAR_A")
    
#     if result['success']:
#         print(f"✅ 성공 (유형: {result['exit_type']})")
#         print(f"   총 이동: {result['total_moves']}회")
#         print(f"   메시지: {result['message']}")
        
#         for i, step in enumerate(result['steps'], 1):
#             action_kr = {'reposition': '재배치', 'exit': '출차'}.get(step['action'], step['action'])
#             print(f"\n   단계 {i}: {action_kr} - {step['vehicle_id']}")
#             print(f"   {step['from']} → {step['to']}")
#             print(f"   경로: {' → '.join(map(str, step['path']))}")
    
#     visualize_parking()

# if __name__ == "__main__":
#     test_communication()

"""
3x4 팔레트 리프트 주차장 - 통신 테스트용 핵심 API (제약사항 반영)

주차장 구조 및 제약사항:
- (0,0): 입구 - 차량 진입점
- (0,1): 입차 통로 - 통과만 가능, 주차 불가
- (1,0): 카메라 위치 - 차량 통행 불가
- (2,1): 출차 통로 - 통과만 가능, 주차 불가  
- (2,0): 출구 - 차량 출발점

실제 주차 가능 공간: (0,2), (0,3), (1,1), (1,2), (1,3), (2,2), (2,3) - 총 7개
"""

from typing import List, Tuple, Dict, Optional
from collections import deque

# ========== 설정 ==========
GRID_SIZE = (3, 4)
ENTRY_POINT = (0, 0)      # 입구
ENTRY_PATH = (0, 1)       # 입차 필수 경로 (주차 불가)
CAMERA_POINT = (1, 0)     # 카메라 위치 (통행 불가)
EXIT_PATH = (2, 1)        # 출차 필수 경로 (주차 불가)
EXIT_POINT = (2, 0)       # 출구

# 실제 주차 가능한 공간 (7개)
PARKING_SPACES = {(0, 2), (0, 3), (1, 1), (1, 2), (1, 3), (2, 2), (2, 3)}

# 차량이 통행할 수 없는 위치
BLOCKED_POSITIONS = {CAMERA_POINT}

# 통과만 가능하고 주차 불가능한 위치
TRANSIT_ONLY = {ENTRY_PATH, EXIT_PATH}

# 전역 주차장 상태
parking_grid = {}

# ========== 핵심 유틸리티 함수 ==========

def is_valid_position(pos: Tuple[int, int]) -> bool:
    """위치가 유효한지 확인 (차량이 갈 수 있는 위치)"""
    row, col = pos
    if not (0 <= row < GRID_SIZE[0] and 0 <= col < GRID_SIZE[1]):
        return False
    if pos in BLOCKED_POSITIONS:  # 카메라 위치는 통행 불가
        return False
    return True

def find_shortest_path(start: Tuple[int, int], end: Tuple[int, int], 
                      occupied_positions: set = None) -> List[Tuple[int, int]]:
    """
    BFS를 이용한 최단 경로 찾기
    입차/출차 제약사항을 고려한 경로 탐색
    """
    if occupied_positions is None:
        occupied_positions = set()
    
    if start == end:
        return [start]
    
    queue = deque([(start, [start])])
    visited = {start}
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    while queue:
        current, path = queue.popleft()
        
        for dr, dc in directions:
            new_row, new_col = current[0] + dr, current[1] + dc
            new_pos = (new_row, new_col)
            
            # 유효한 위치인지 확인
            if not is_valid_position(new_pos):
                continue
            
            if new_pos in visited:
                continue
            
            # 점유된 위치는 피함 (목적지와 통과 경로 제외)
            if new_pos in occupied_positions and new_pos != end and new_pos not in TRANSIT_ONLY:
                continue
            
            if new_pos == end:
                return path + [end]
            
            visited.add(new_pos)
            queue.append((new_pos, path + [new_pos]))
    
    return []

def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    """맨하탄 거리 계산"""
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

def calculate_entry_cost(spot: Tuple[int, int]) -> float:
    """입차 비용 계산 - 입구에서 입차통로를 거쳐 주차위치까지"""
    # 입차는 반드시 (0,0) → (0,1) → 주차위치 경로를 따름
    if spot[0] == 0:  # 첫 번째 행의 경우
        # (0,0) → (0,1) → (0,2) or (0,3)
        return 1 + (spot[1] - 1)  # (0,1)까지 1 + 추가 이동
    else:
        # (0,0) → (0,1) → ... → 주차위치
        occupied = set(parking_grid.keys())
        # 입차통로를 거쳐서 가는 경로
        path_through_entry = find_shortest_path(ENTRY_PATH, spot, occupied)
        if path_through_entry:
            return 1 + len(path_through_entry) - 1  # (0,0)→(0,1) 1회 + 나머지
        else:
            return float('inf')

def calculate_exit_cost(spot: Tuple[int, int]) -> float:
    """출차 비용 계산 - 주차위치에서 출차통로를 거쳐 출구까지"""
    # 출차는 반드시 주차위치 → (2,1) → (2,0) 경로를 따름
    if spot[0] == 2:  # 세 번째 행의 경우
        # (2,2) or (2,3) → (2,1) → (2,0)
        return (spot[1] - 1) + 1  # (2,1)까지 + 출구까지 1
    else:
        # 주차위치 → ... → (2,1) → (2,0)
        path_to_exit_path = find_shortest_path(spot, EXIT_PATH, set())
        if path_to_exit_path:
            return len(path_to_exit_path) - 1 + 1  # (2,1)까지 + 출구까지 1
        else:
            return manhattan_distance(spot, EXIT_PATH) + 1

# ========== 입차 API ==========

def process_entry(vehicle_id: str) -> Dict:
    """
    차량 입차 처리 - 최적 위치 선택 및 경로 반환
    입차는 반드시 (0,0) → (0,1) → 주차위치 순서로 진행
    
    전략: 3열부터 채워서 나중에 들어온 차가 먼저 나가기 쉽도록 함
    
    Args:
        vehicle_id: 입차할 차량 번호
    
    Returns:
        {
            'success': 성공 여부,
            'vehicle_id': 차량 번호,
            'parking_position': (row, col) 또는 None,
            'path': [(row, col), ...] 이동 경로,
            'moves': 이동 횟수,
            'message': 상태 메시지
        }
    """
    global parking_grid
    
    # 사용 가능한 주차 공간 확인
    available_spots = [pos for pos in PARKING_SPACES if pos not in parking_grid]
    
    if not available_spots:
        return {
            'success': False,
            'vehicle_id': vehicle_id,
            'parking_position': None,
            'path': [],
            'moves': 0,
            'message': '주차장이 만차입니다'
        }
    
    # 최적 위치 선택 (개선된 전략)
    best_spot = None
    best_cost = float('inf')
    best_path = []
    
    for spot in available_spots:
        # 입차 비용 계산
        entry_cost = calculate_entry_cost(spot)
        
        # 출차 비용 계산
        exit_cost = calculate_exit_cost(spot)
        
        # 깊이 보너스 (안쪽일수록 좋음 - 3열 우선)
        # 3열: 보너스 -2, 2열: 보너스 -1, 1열: 보너스 0
        depth_bonus = -(3 - spot[1])  # 음수로 비용 감소 효과
        
        # 행 우선순위 (2행 우선 - 출구에 가까움)
        # 2행: 보너스 -0.5, 1행: 보너스 0, 0행: 페널티 +0.5
        row_priority = (spot[0] - 2) * 0.5
        # 총 비용 (가중치 조정)
        # 입차 비용은 낮게, 출차 효율성과 깊이를 중시
        total_cost = (entry_cost * 0.2 +      # 입차 비용 가중치 감소
                     exit_cost * 0.3 +        # 출차 비용 적당히
                     depth_bonus * 1.5 +      # 깊이 보너스 크게
                     row_priority * 0.5)      # 행 우선순위 추가
        
        print(spot, entry_cost, exit_cost, depth_bonus, row_priority, total_cost)
        
        if total_cost < best_cost:
            best_cost = total_cost
            best_spot = spot
    
    if best_spot:
        # 실제 경로 생성: (0,0) → (0,1) → ... → best_spot
        occupied = set(parking_grid.keys())
        
        # 입구에서 입차통로까지
        path_to_entry = [ENTRY_POINT, ENTRY_PATH]
        
        # 입차통로에서 주차위치까지
        if best_spot[0] == 0:  # 첫 번째 행
            # 직접 이동
            for col in range(2, best_spot[1] + 1):
                path_to_entry.append((0, col))
        else:
            # 입차통로에서 주차위치까지 최단 경로
            path_from_entry = find_shortest_path(ENTRY_PATH, best_spot, occupied)
            if path_from_entry and len(path_from_entry) > 1:
                path_to_entry.extend(path_from_entry[1:])  # 시작점 제외
        
        best_path = path_to_entry
        
        # 주차장 상태 업데이트
        parking_grid[best_spot] = vehicle_id
        
        return {
            'success': True,
            'vehicle_id': vehicle_id,
            'parking_position': best_spot,
            'path': best_path,
            'moves': len(best_path) - 1,
            'message': f'차량 {vehicle_id}를 위치 {best_spot}에 주차합니다'
        }
    else:
        return {
            'success': False,
            'vehicle_id': vehicle_id,
            'parking_position': None,
            'path': [],
            'moves': 0,
            'message': '주차 가능한 위치를 찾을 수 없습니다'
        }

# ========== 출차 API ==========

def find_blocking_vehicles_for_exit(target_pos: Tuple[int, int]) -> List[Tuple[int, int]]:
    """
    출차를 막고 있는 차량들 찾기
    출차는 반드시 (2,1)을 거쳐야 하므로 이를 고려
    """
    global parking_grid
    occupied = set(parking_grid.keys())
    
    # 목표 위치에서 출차통로(2,1)까지 경로
    path_to_exit_path = find_shortest_path(target_pos, EXIT_PATH, occupied - {target_pos})
    
    # 출차통로에서 출구까지는 항상 가능 (2,1) → (2,0)
    if path_to_exit_path:
        # 전체 출차 경로 구성
        full_exit_path = path_to_exit_path + [EXIT_POINT]
        return []  # 직접 출차 가능
    
    # 블로킹 차량 찾기
    blocking = []
    for pos in occupied:
        if pos == target_pos:
            continue
        
        # 해당 차량을 제거했을 때 출차 가능한지 확인
        temp_occupied = occupied - {pos, target_pos}
        test_path = find_shortest_path(target_pos, EXIT_PATH, temp_occupied)
        
        if test_path:
            blocking.append(pos)
    
    # 최소한의 차량만 선택
    if blocking:
        blocking.sort(key=lambda p: manhattan_distance(target_pos, p))
        return blocking[:min(2, len(blocking))]  # 최대 2대만
    
    return blocking

def process_exit(vehicle_id: str) -> Dict:
    """
    차량 출차 처리 - 출차 경로 및 재배치 계획 반환
    출차는 반드시 주차위치 → (2,1) → (2,0) 순서로 진행
    
    Args:
        vehicle_id: 출차할 차량 번호
    
    Returns:
        {
            'success': 성공 여부,
            'vehicle_id': 차량 번호,
            'exit_type': 'direct' 또는 'complex',
            'total_moves': 총 이동 횟수,
            'steps': 단계별 실행 계획,
            'message': 상태 메시지
        }
    """
    global parking_grid
    
    # 차량 위치 찾기
    target_pos = None
    for pos, car_id in parking_grid.items():
        if car_id == vehicle_id:
            target_pos = pos
            break
    
    if target_pos is None:
        return {
            'success': False,
            'vehicle_id': vehicle_id,
            'exit_type': 'error',
            'total_moves': 0,
            'steps': [],
            'message': f'차량 {vehicle_id}를 찾을 수 없습니다'
        }
    
    # 직접 출차 가능 여부 확인
    occupied = set(parking_grid.keys())
    
    # 주차위치 → (2,1) 경로
    path_to_exit_path = find_shortest_path(target_pos, EXIT_PATH, occupied - {target_pos})
    
    if path_to_exit_path:
        # (2,1) → (2,0) 추가
        full_path = path_to_exit_path + [EXIT_POINT]
        
        # 직접 출차 가능
        parking_grid.pop(target_pos)
        
        return {
            'success': True,
            'vehicle_id': vehicle_id,
            'exit_type': 'direct',
            'total_moves': len(full_path) - 1,
            'steps': [{
                'action': 'exit',
                'vehicle_id': vehicle_id,
                'from': target_pos,
                'to': EXIT_POINT,
                'path': full_path
            }],
            'message': f'차량 {vehicle_id} 직접 출차 가능'
        }
    
    # 블로킹 차량 재배치 필요
    blocking_vehicles = find_blocking_vehicles_for_exit(target_pos)
    
    if not blocking_vehicles:
        return {
            'success': False,
            'vehicle_id': vehicle_id,
            'exit_type': 'error',
            'total_moves': 0,
            'steps': [],
            'message': '출차 경로를 찾을 수 없습니다'
        }
    
    # 재배치 계획 수립
    steps = []
    total_moves = 0
    temp_grid = parking_grid.copy()
    
    # 블로킹 차량들 임시 이동
    for blocker_pos in blocking_vehicles:
        blocker_id = temp_grid[blocker_pos]
        
        # 임시 위치 찾기 (출차 경로를 방해하지 않는 곳)
        available = [pos for pos in PARKING_SPACES if pos not in temp_grid]
        
        # 출차 경로에서 먼 곳 우선
        if available:
            # (2,1)과 목표 위치 사이를 피하는 위치 선택
            temp_pos = max(available, key=lambda p: manhattan_distance(p, EXIT_PATH))
        else:
            continue  # 이동할 곳이 없으면 스킵
        
        # 이동 경로 계산
        path = find_shortest_path(blocker_pos, temp_pos, 
                                set(temp_grid.keys()) - {blocker_pos})
        
        if path:
            steps.append({
                'action': 'reposition',
                'vehicle_id': blocker_id,
                'from': blocker_pos,
                'to': temp_pos,
                'path': path
            })
            
            del temp_grid[blocker_pos]
            temp_grid[temp_pos] = blocker_id
            
            total_moves += len(path) - 1
    
    # 목표 차량 출차
    path_to_exit = find_shortest_path(target_pos, EXIT_PATH, 
                                     set(temp_grid.keys()) - {target_pos})
    
    if path_to_exit:
        full_exit_path = path_to_exit + [EXIT_POINT]
        
        steps.append({
            'action': 'exit',
            'vehicle_id': vehicle_id,
            'from': target_pos,
            'to': EXIT_POINT,
            'path': full_exit_path
        })
        
        total_moves += len(full_exit_path) - 1
        
        # 실제 주차장 상태 업데이트
        parking_grid.pop(target_pos)
        
        # 재배치된 차량들 위치 업데이트
        for step in steps[:-1]:
            if step['action'] == 'reposition':
                # 기존 위치에서 제거
                for pos, vid in list(parking_grid.items()):
                    if vid == step['vehicle_id']:
                        del parking_grid[pos]
                        break
                # 새 위치에 추가
                parking_grid[step['to']] = step['vehicle_id']
    
    return {
        'success': True,
        'vehicle_id': vehicle_id,
        'exit_type': 'complex',
        'total_moves': total_moves,
        'steps': steps,
        'message': f'차량 {len(blocking_vehicles)}대 재배치 후 {vehicle_id} 출차'
    }

# ========== 상태 조회 API ==========

def get_parking_status() -> Dict:
    """현재 주차장 상태 조회"""
    global parking_grid
    
    total = len(PARKING_SPACES)
    occupied = len(parking_grid)
    
    return {
        'total_spaces': total,
        'occupied': occupied,
        'available': total - occupied,
        'occupancy_rate': round((occupied / total) * 100, 1),
        'vehicles': {str(pos): vid for pos, vid in parking_grid.items()}
    }

def reset_parking():
    """주차장 초기화 (테스트용)"""
    global parking_grid
    parking_grid = {}
    return {'success': True, 'message': '주차장이 초기화되었습니다'}

def visualize_parking():
    """주차장 상태 시각화"""
    print("\n=== 주차장 현황 ===")
    grid = [['   ' for _ in range(4)] for _ in range(3)]
    
    # 특수 위치 표시
    grid[0][0] = ' IN'  # 입구
    grid[0][1] = ' ↓ '  # 입차 통로
    grid[1][0] = 'CAM'  # 카메라
    grid[2][1] = ' ↓ '  # 출차 통로
    grid[2][0] = ' EX'  # 출구
    
    # 주차된 차량 표시
    for (row, col), vehicle_id in parking_grid.items():
        if len(vehicle_id) > 3:
            grid[row][col] = vehicle_id[-3:]
        else:
            grid[row][col] = vehicle_id
    
    # 빈 주차공간 표시
    for row, col in PARKING_SPACES:
        if (row, col) not in parking_grid and grid[row][col] == '   ':
            grid[row][col] = ' □ '
    
    # 출력
    print("     0     1     2     3")
    print("   +" + "-----+" * 4)
    for i, row in enumerate(grid):
        print(f" {i} |", end="")
        for cell in row:
            print(f" {cell} |", end="")
        print()
        print("   +" + "-----+" * 4)

# ========== 테스트 코드 ==========

def test_communication():
    """통신 테스트 시뮬레이션"""
    print("=" * 60)
    print("🚗 주차장 통신 API 테스트 (제약사항 반영)")
    print("=" * 60)
    print("\n제약사항:")
    print("- 입차: (0,0) → (0,1) → 주차위치")
    print("- 출차: 주차위치 → (2,1) → (2,0)")
    print("- (1,0)은 카메라 위치로 통행 불가")
    print("- (0,1)과 (2,1)은 통로로 주차 불가")
    
    # 초기화
    reset_parking()
    visualize_parking()
    
    # 테스트 1: 입차
    print("\n[TEST 1] 순차 입차")
    vehicles_to_enter = ["CAR_001", "CAR_002", "CAR_003", "CAR_004"]
    
    for vehicle_id in vehicles_to_enter:
        print(f"\n📥 입차 요청: {vehicle_id}")
        result = process_entry(vehicle_id)
        
        if result['success']:
            print(f"✅ 성공")
            print(f"   주차 위치: {result['parking_position']}")
            print(f"   이동 경로: {' → '.join(map(str, result['path']))}")
            print(f"   이동 횟수: {result['moves']}")
        else:
            print(f"❌ 실패: {result['message']}")
    
    visualize_parking()
    
    # 현재 상태
    print("\n[STATUS] 현재 주차장 상태")
    status = get_parking_status()
    print(f"   점유율: {status['occupancy_rate']}% ({status['occupied']}/{status['total_spaces']})")
    
    # 테스트 2: 간단한 출차
    if "CAR_004" in parking_grid.values():
        print("\n[TEST 2] 간단한 출차")
        print(f"\n📤 출차 요청: CAR_004")
        result = process_exit("CAR_004")
        
        if result['success']:
            print(f"✅ 성공 (유형: {result['exit_type']})")
            print(f"   총 이동: {result['total_moves']}회")
            for step in result['steps']:
                print(f"   - {step['vehicle_id']}: {step['from']} → {step['to']}")
                print(f"     경로: {' → '.join(map(str, step['path']))}")
    
    # 테스트 3: 복잡한 출차 시나리오
    print("\n[TEST 3] 복잡한 출차 시나리오 설정")
    reset_parking()
    
    # 블로킹 상황 만들기
    parking_grid[(0, 3)] = "CAR_A"  # 가장 안쪽
    parking_grid[(0, 2)] = "CAR_B"  # A를 블로킹
    parking_grid[(1, 1)] = "CAR_C"
    parking_grid[(2, 2)] = "CAR_D"
    
    visualize_parking()
    
    print(f"\n📤 복잡한 출차: CAR_A (블로킹 예상)")
    result = process_exit("CAR_A")
    
    if result['success']:
        print(f"✅ 성공 (유형: {result['exit_type']})")
        print(f"   총 이동: {result['total_moves']}회")
        print(f"   메시지: {result['message']}")
        
        for i, step in enumerate(result['steps'], 1):
            action_kr = {'reposition': '재배치', 'exit': '출차'}.get(step['action'], step['action'])
            print(f"\n   단계 {i}: {action_kr} - {step['vehicle_id']}")
            print(f"   {step['from']} → {step['to']}")
            print(f"   경로: {' → '.join(map(str, step['path']))}")
    
    visualize_parking()

if __name__ == "__main__":
    test_communication()