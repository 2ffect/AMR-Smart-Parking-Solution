# resources/simulation.py
from flask import Blueprint, request, jsonify
import copy
from collections import deque

simulation_bp = Blueprint("simulation", __name__, url_prefix="/simulation")

# [ADD] 모든 /simulation/* 경로의 CORS Preflight(OPTIONS)를 일괄 처리
@simulation_bp.before_request
def _handle_cors_preflight():
    # 브라우저의 사전요청은 본 로직을 타지 않고 여기서 200으로 즉시 응답
    if request.method == 'OPTIONS':
        return ('', 200)

class ParkingLot:
    def __init__(self):
        # 출구는 항상 (2, 0) 위치
        self.exit_position = (2, 0)
    
    def find_car_position(self, grid, car_number):
        """특정 차량의 위치를 찾습니다."""
        for row in range(3):
            for col in range(3):
                if grid[row][col] == car_number:
                    return (row, col)
        return None
    
    def find_empty_spaces(self, grid):
        """빈 공간들의 위치를 찾습니다."""
        empty_spaces = []
        for row in range(3):
            for col in range(3):
                if grid[row][col] == 0:
                    empty_spaces.append((row, col))
        return empty_spaces
    
    def is_adjacent(self, pos1, pos2):
        # 인접한지 확인
        row_diff = abs(pos1[0] - pos2[0])
        col_diff = abs(pos1[1] - pos2[1])
        return (row_diff == 1 and col_diff == 0) or (row_diff == 0 and col_diff == 1)
    
    def can_exit_directly(self, grid, car_number):
        """차량이 바로 출구로 나갈 수 있는지 확인합니다."""
        car_pos = self.find_car_position(grid, car_number)
        if not car_pos:
            return False
        
        if car_pos == self.exit_position:
            return True
        # 출구가 비어있고, 차량이 출구와 인접한지 확인
        return (grid[self.exit_position[0]][self.exit_position[1]] == 0 and 
                self.is_adjacent(car_pos, self.exit_position))
    
    def move_car_to_exit(self, grid, car_number):
        """차량을 출구로 이동시킵니다."""
        car_pos = self.find_car_position(grid, car_number)
        if not car_pos:
            return None, "차량을 찾을 수 없습니다."

        if car_pos == self.exit_position:
            new_grid = copy.deepcopy(grid)
            new_grid[car_pos[0]][car_pos[1]] = 0
            return new_grid, f"차량 {car_number}번이 성공적으로 출차했습니다."
        
        if not self.can_exit_directly(grid, car_number):
            return None, "차량이 출구로 바로 이동할 수 없습니다."
        
        # 새로운 그리드 생성
        new_grid = copy.deepcopy(grid)
        new_grid[car_pos[0]][car_pos[1]] = 0  # 차량이 있던 자리를 비움
        # 차량이 출구로 나가므로 출구 자리는 여전히 0으로 유지
        
        return new_grid, f"차량 {car_number}번이 성공적으로 출차했습니다."
    
    def get_possible_moves(self, grid):
        """현재 상태에서 가능한 모든 이동을 반환합니다."""
        moves = []
        empty_spaces = self.find_empty_spaces(grid)
        
        for empty_pos in empty_spaces:
            # 빈 공간과 인접한 차량들을 찾기
            for row in range(3):
                for col in range(3):
                    if grid[row][col] != 0:  # 차량이 있는 경우
                        car_pos = (row, col)
                        if self.is_adjacent(car_pos, empty_pos):
                            # 이동 가능
                            new_grid = copy.deepcopy(grid)
                            car_number = grid[row][col]
                            new_grid[row][col] = 0
                            new_grid[empty_pos[0]][empty_pos[1]] = car_number
                            
                            moves.append({
                                'grid': new_grid,
                                'car': car_number,
                                'from': car_pos,
                                'to': empty_pos,
                                'description': f"차량 {car_number}번을 ({car_pos[0]},{car_pos[1]}) → ({empty_pos[0]},{empty_pos[1]})로 이동"
                            })
        
        return moves
    
    def find_rearrangement_path(self, grid, target_car):
        """특정 차량이 출구로 나갈 수 있도록 다른 차량들을 재배치하는 경로를 찾습니다."""
        if self.can_exit_directly(grid, target_car):
            car_pos = self.find_car_position(grid, target_car)
            return [{
                'grid': grid,
                'car': target_car,
                'from': car_pos,
                'to': self.exit_position,
                'description': f"차량 {target_car}번이 바로 출차 가능합니다."
            }], "재배치 불필요"
        
        # BFS를 사용하여 최적 경로 탐색
        queue = deque([(grid, [])])
        visited = set()
        visited.add(str(grid))
        
        max_moves = 20  # 최대 이동 횟수 제한
        
        while queue:
            current_grid, path = queue.popleft()
            
            if len(path) >= max_moves:
                continue
            
            # 목표 차량이 출구로 나갈 수 있는지 확인
            if self.can_exit_directly(current_grid, target_car):
                car_pos = self.find_car_position(current_grid, target_car)
                final_move = {
                    'grid': current_grid,
                    'car': target_car,
                    'from': car_pos,
                    'to': self.exit_position,
                    'description': f"차량 {target_car}번이 출차합니다."
                }
                return path + [final_move], "재배치 경로를 찾았습니다."
            
            # 가능한 모든 이동 탐색
            for move in self.get_possible_moves(current_grid):
                grid_str = str(move['grid'])
                if grid_str not in visited:
                    visited.add(grid_str)
                    new_path = path + [move]
                    queue.append((move['grid'], new_path))
        
        return None, "재배치 경로를 찾을 수 없습니다."
    
    def find_exit_sequence(self, grid):
        """모든 차량이 순서대로 나갈 수 있는 경로를 찾습니다."""
        steps = []
        current_grid = copy.deepcopy(grid)
        
        # 현재 주차장에 있는 모든 차량 찾기
        cars = []
        for row in range(3):
            for col in range(3):
                if current_grid[row][col] != 0:
                    cars.append(current_grid[row][col])
        
        cars.sort()  # 차량 번호 순으로 정렬
        
        for car in cars:
            # 각 차량에 대해 출차 경로 찾기
            moves, message = self.find_rearrangement_path(current_grid, car)
            if moves:
                steps.extend(moves)
                # 마지막 상태 업데이트 (차량이 나간 후)
                if moves:
                    last_move = moves[-1]
                    current_grid = copy.deepcopy(last_move['grid'])
                    # 차량이 출차했으므로 해당 위치를 비움
                    car_pos = last_move['from']
                    current_grid[car_pos[0]][car_pos[1]] = 0
            else:
                return None, f"차량 {car}번의 출차 경로를 찾을 수 없습니다."
        
        return steps, "전체 출차 경로를 찾았습니다."

parking_lot = ParkingLot()

@simulation_bp.route('/move_to_exit', methods=['POST', 'OPTIONS'])
def move_to_exit():
    """차량을 출구로 이동시키는 API"""
    # ✅ Preflight(OPTIONS) 즉시 응답
    if request.method == 'OPTIONS':
        return ('', 200)

    try:
        data = request.get_json()
        # 요청 데이터 검증
        required_fields = ['grid', 'car_number', 'from_position']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'필수 필드가 누락되었습니다: {field}'
                }), 400
        
        grid = data['grid']
        car_number = data['car_number']
        
        # 차량을 출구로 이동
        new_grid, message = parking_lot.move_car_to_exit(grid, car_number)
        
        if new_grid is None:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        return jsonify({
            'success': True,
            'message': message,
            'new_grid': new_grid,
            'exited_car': car_number
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'서버 오류: {str(e)}'
        }), 500


@simulation_bp.route('/rearrange_for_exit', methods=['POST', 'OPTIONS'])
def rearrange_for_exit():
    """특정 차량이 나갈 수 있도록 다른 차량들을 재배치하는 API"""
    # ✅ Preflight(OPTIONS) 즉시 응답
    if request.method == 'OPTIONS':
        return ('', 200)

    try:
        data = request.get_json()
        if not data or 'grid' not in data or 'target_car' not in data:
            return jsonify({
                'success': False,
                'message': '그리드와 목표 차량 정보가 필요합니다.'
            }), 400
        
        grid = data['grid']
        target_car = data['target_car']
        
        movement_steps, message = parking_lot.find_rearrangement_path(grid, target_car)
        if movement_steps is None:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        return jsonify({
            'success': True,
            'message': message,
            'movement_steps': movement_steps,
            'total_moves': len(movement_steps)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'서버 오류: {str(e)}'
        }), 500


@simulation_bp.route('/find_exit_path', methods=['POST', 'OPTIONS'])  # ❌ '' 제거
def find_exit_path():
    """모든 차량의 출차 경로를 찾는 API"""
    # ✅ Preflight(OPTIONS) 즉시 응답
    if request.method == 'OPTIONS':
        return ('', 200)

    try:
        data = request.get_json()
        if not data or 'grid' not in data:
            return jsonify({
                'success': False,
                'message': '그리드 데이터가 필요합니다.'
            }), 400
        
        grid = data['grid']
        path_steps, message = parking_lot.find_exit_sequence(grid)
        if path_steps is None:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        return jsonify({
            'success': True,
            'message': message,
            'path_steps': path_steps,
            'total_steps': len(path_steps)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'서버 오류: {str(e)}'
        }), 500


@simulation_bp.route('/check_exit_status', methods=['POST', 'OPTIONS'])
def check_exit_status():
    """현재 상태에서 어떤 차량이 바로 나갈 수 있는지 확인하는 API"""
    # ✅ Preflight(OPTIONS) 즉시 응답
    if request.method == 'OPTIONS':
        return ('', 200)

    try:
        data = request.get_json()
        if not data or 'grid' not in data:
            return jsonify({
                'success': False,
                'message': '그리드 데이터가 필요합니다.'
            }), 400
        
        grid = data['grid']
        cars_in_lot = []
        exit_ready_cars = []
        
        for row in range(3):
            for col in range(3):
                if grid[row][col] != 0:
                    car_number = grid[row][col]
                    cars_in_lot.append(car_number)
                    if parking_lot.can_exit_directly(grid, car_number):
                        exit_ready_cars.append(car_number)
        
        return jsonify({
            'success': True,
            'cars_in_lot': cars_in_lot,
            'exit_ready_cars': exit_ready_cars,
            'total_cars': len(cars_in_lot),
            'exit_position': parking_lot.exit_position
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'서버 오류: {str(e)}'
        }), 500


@simulation_bp.route('/health', methods=['GET'])
def health_check():
    """서버 상태 확인 API"""
    return jsonify({
        'status': 'healthy',
        'message': '자율 주차 API 서버가 정상 동작 중입니다.',
        'exit_position': parking_lot.exit_position
    })