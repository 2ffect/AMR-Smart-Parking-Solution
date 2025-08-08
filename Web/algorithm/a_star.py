import heapq
import time, os

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

class Node:
    """
    A* 알고리즘의 각 상태(노드)를 표현하는 클래스
    """
    def __init__(self, state, parent=None, g=0, h=0):
        self.state = state
        self.parent = parent
        self.g = g  # 시작점부터 현재까지의 비용
        self.h = h  # 현재부터 목표까지의 추정 비용 (휴리스틱)
        self.f = g + h  # 총 예상 비용

    # 우선순위 큐(heapq)에서 f값을 기준으로 노드를 비교하기 위한 메서드
    def __lt__(self, other):
        return self.f < other.f

    # 상태를 문자열로 표현하여 closed_set에서 쉽게 비교하기 위함
    def __str__(self):
        # 상태를 튜플/리스트 형태에 상관없이 평탄화하여 문자열로 변환
        return ''.join(str(cell) for row in self.state for cell in row)

class PuzzleSolver:
    """
    A* 알고리즘을 사용하여 8-슬라이딩 퍼즐을 푸는 클래스
    """
    def __init__(self, initial_state, target_number, goal_position):
        self.initial_state = initial_state
        self.target_number = target_number
        self.goal_position = goal_position

    def solve(self):
        """
        A* 알고리즘의 메인 루프를 실행하여 퍼즐을 푼다.
        """
        # 1. 초기화
        start_node = Node(self.initial_state, g=0, h=self._calculate_manhattan_distance(self.initial_state))
        
        # open_list는 f값이 가장 낮은 노드가 항상 맨 앞에 오는 우선순위 큐
        open_list = []
        heapq.heappush(open_list, start_node)
        
        # closed_set은 이미 방문한 노드의 상태를 저장하여 중복 탐색 방지
        closed_set = set()

        # 2. 메인 루프
        while open_list:
            # f값이 가장 낮은 노드를 현재 노드로 선택
            current_node = heapq.heappop(open_list)

            # 현재 상태를 closed_set에 추가
            closed_set.add(str(current_node))

            # 목표 달성 확인
            current_pos = self._find_position(current_node.state, self.target_number)
            if current_pos == self.goal_position:
                return self._reconstruct_path(current_node) # 성공! 경로 반환

            # 3. 이웃 노드(다음 상태) 생성 및 처리
            for neighbor_state in self._get_neighbors(current_node.state):
                # 이미 탐색한 상태는 건너뜀
                if str(Node(neighbor_state)) in closed_set:
                        continue

                # 이웃 노드 생성
                neighbor_node = Node(
                    state=neighbor_state,
                    parent=current_node,
                    g=current_node.g + 1,
                    h=self._calculate_manhattan_distance(neighbor_state)
                )

                # open_list에 이미 있는지, 더 나은 경로인지 확인
                is_in_open = False
                for node_in_open in open_list:
                    if str(node_in_open) == str(neighbor_node):
                        is_in_open = True
                        if neighbor_node.g < node_in_open.g:
                            # 기존 경로보다 더 효율적이면 정보 업데이트 (실제 구현에서는 복잡하므로, 여기서는 간단히 처리)
                            # heapq는 직접 업데이트를 지원하지 않으므로, 더 나은 경로를 찾으면 그냥 추가한다.
                            # f값이 낮아 먼저 나오게 되므로 효과는 비슷하다.
                            pass 
                        break

                if not is_in_open:
                    heapq.heappush(open_list, neighbor_node)

        return None # 해법을 찾지 못한 경우

    def _calculate_manhattan_distance(self, state):
        """
        목표 숫자의 현재 위치와 목표 위치 사이의 맨해튼 거리를 계산 (h값)
        """
        current_pos = self._find_position(state, self.target_number)
        if current_pos is None:
            return float('inf')
        return abs(current_pos[0] - self.goal_position[0]) + abs(current_pos[1] - self.goal_position[1])

    def _find_position(self, state, number):
        """
        주어진 상태(state)에서 특정 숫자의 위치(행, 열)를 찾는다.
        """
        for r, row in enumerate(state):
            for c, col in enumerate(row):
                if col == number:
                    return (r, c)
        return None

    def _get_neighbors(self, state):
        """
        현재 상태에서 빈칸(0)을 움직여 만들 수 있는 모든 다음 상태를 반환
        """
        neighbors = []
        blank_pos = self._find_position(state, 0)
        row, col = blank_pos
        
        # 상, 하, 좌, 우 이동 방향
        moves = [(0, 1), (0, -1), (1, 0), (-1, 0)]

        for dr, dc in moves:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 3 and 0 <= new_col < 3:
                # 새로운 상태를 만들기 위해 깊은 복사
                new_state = [list(r) for r in state]
                # 빈칸과 숫자 교환
                new_state[row][col], new_state[new_row][new_col] = new_state[new_row][new_col], new_state[row][col]
                neighbors.append(tuple(map(tuple, new_state))) # 튜플로 변환하여 set에 저장 가능하게 함
        
        return neighbors

    def _reconstruct_path(self, node):
        """
        목표 노드에서부터 부모를 거슬러 올라가 전체 경로를 생성
        """
        path = []
        current = node
        while current is not None:
            path.append(current.state)
            current = current.parent
        return path[::-1] # 경로를 뒤집어서 시작부터 목표 순으로 반환

# --- 코드 실행 예시 ---
if __name__ == '__main__':
    # 초기 상태 설정
    initial = (
        (1, 2, 3, 4),
        (5, 6, 7, 8),
        (9, 10, 11, 12),
        (0, 13, 14, 15)
    )

    # 목표 설정: 6번 타일을 (1, 1) 위치(가운데)로 옮기기
    target_num = 8
    goal_pos = (3, 0)

    # 솔버 객체 생성 및 실행
    solver = PuzzleSolver(initial, target_num, goal_pos)
    path = solver.solve()

    # 결과 출력
    if path:
        print(f"'{target_num}'을(를) {goal_pos} 위치로 옮기는 경로를 찾았습니다!")
        print(f"총 이동 횟수: {len(path) - 1}회")
        print("-" * 20)
        for i, state in enumerate(path):
            clear_screen()
            print(f"Step {i}:")
            for row in state:
                print(" ".join(map(str, row)).replace('0', '■'))
            # print()
            time.sleep(1)
    else:
        print("해법을 찾지 못했습니다.")