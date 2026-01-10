"""
게임 월드 관리: 맵 생성, BFS, 이동/충돌 처리, VIEW 패치 생성
"""
import random
from typing import List, Tuple, Optional, Dict
from collections import deque


class GameWorld:
    """게임 월드 상태"""
    
    def __init__(self, seed: int, w: int = 15, h: int = 15, vision_r: int = 2, turn_limit: int = 100):
        self.seed = seed
        self.w = w
        self.h = h
        self.vision_r = vision_r
        self.turn_limit = turn_limit
        
        random.seed(seed)
        
        # 맵 생성
        self.map_grid = self._generate_map()
        
        # 골 위치 선택
        self.goal = self._select_goal()
        
        # 공정한 시작 위치 선택
        self.start_a, self.start_b = self._select_fair_starts()
        
        # 현재 위치
        self.pos_a = list(self.start_a)
        self.pos_b = list(self.start_b)
        
        # 턴 카운터
        self.turn = 0
    
    def _generate_map(self) -> List[str]:
        """맵 생성 (간단한 랜덤 맵, '#' 벽, '.' 빈칸)"""
        grid = []
        wall_prob = 0.2  # 벽 생성 확률
        
        for y in range(self.h):
            row = ""
            for x in range(self.w):
                # 경계는 벽으로
                if x == 0 or x == self.w - 1 or y == 0 or y == self.h - 1:
                    row += '#'
                else:
                    row += '#' if random.random() < wall_prob else '.'
            grid.append(row)
        
        # 최소한의 연결성 보장 (중앙 영역은 빈칸으로)
        center_x, center_y = self.w // 2, self.h // 2
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                x, y = center_x + dx, center_y + dy
                if 0 < x < self.w - 1 and 0 < y < self.h - 1:
                    row = grid[y]
                    grid[y] = row[:x] + '.' + row[x+1:]
        
        return grid
    
    def _get_empty_cells(self) -> List[Tuple[int, int]]:
        """빈칸 좌표 리스트"""
        cells = []
        for y in range(self.h):
            for x in range(self.w):
                if self.map_grid[y][x] == '.':
                    cells.append((x, y))
        return cells
    
    def _bfs_distance(self, start: Tuple[int, int], goal: Tuple[int, int]) -> Optional[int]:
        """BFS로 최단 거리 계산 (도달 불가능하면 None)"""
        queue = deque([(start, 0)])
        visited = {start}
        
        while queue:
            (x, y), dist = queue.popleft()
            
            if (x, y) == goal:
                return dist
            
            for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if (nx, ny) not in visited and 0 <= nx < self.w and 0 <= ny < self.h:
                    if self.map_grid[ny][nx] == '.':
                        visited.add((nx, ny))
                        queue.append(((nx, ny), dist + 1))
        
        return None
    
    def _select_goal(self) -> Tuple[int, int]:
        """골 위치 선택"""
        empty_cells = self._get_empty_cells()
        if not empty_cells:
            raise ValueError("No empty cells for goal")
        return random.choice(empty_cells)
    
    def _select_fair_starts(self) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        """공정한 시작 위치 선택 (골까지 거리가 같은 두 위치)"""
        empty_cells = self._get_empty_cells()
        
        # 골까지 거리 계산
        distances = {}
        for cell in empty_cells:
            if cell == self.goal:
                continue
            dist = self._bfs_distance(cell, self.goal)
            if dist is not None:
                distances[cell] = dist
        
        if len(distances) < 2:
            # 충분한 빈칸이 없으면 아무거나
            candidates = [c for c in empty_cells if c != self.goal]
            if len(candidates) < 2:
                raise ValueError("Not enough empty cells for starts")
            return candidates[0], candidates[1]
        
        # 같은 거리인 쌍 찾기
        dist_groups = {}
        for cell, dist in distances.items():
            if dist not in dist_groups:
                dist_groups[dist] = []
            dist_groups[dist].append(cell)
        
        # 가장 많은 셀이 있는 거리 그룹 선택
        best_dist = max(dist_groups.keys(), key=lambda d: len(dist_groups[d]))
        candidates = dist_groups[best_dist]
        
        if len(candidates) < 2:
            # 같은 거리가 2개 미만이면 다른 거리 포함
            all_candidates = list(distances.keys())
            random.shuffle(all_candidates)
            return all_candidates[0], all_candidates[1]
        
        # 같은 거리에서 랜덤 선택
        random.shuffle(candidates)
        return candidates[0], candidates[1]
    
    def get_view_patch(self, pos: List[int], other_pos: List[int]) -> List[str]:
        """VIEW 패치 생성 (2r+1 x 2r+1)"""
        x, y = pos
        ox, oy = other_pos
        gx, gy = self.goal
        r = self.vision_r
        
        patch = []
        for dy in range(-r, r + 1):
            row = ""
            for dx in range(-r, r + 1):
                nx, ny = x + dx, y + dy
                
                # 중앙은 항상 'S' (본인)
                if dx == 0 and dy == 0:
                    row += 'S'
                # 상대가 보이면 'E'
                elif nx == ox and ny == oy:
                    row += 'E'
                # 골이 보이면 'G'
                elif nx == gx and ny == gy:
                    row += 'G'
                # 경계 밖은 '#'
                elif nx < 0 or nx >= self.w or ny < 0 or ny >= self.h:
                    row += '#'
                # 맵 내용
                else:
                    row += self.map_grid[ny][nx]
            
            patch.append(row)
        
        return patch
    
    def apply_action(self, pos: List[int], action: int) -> Tuple[List[int], int]:
        """
        행동 적용 (충돌 체크 없이 단순 이동)
        Returns: (new_pos, result_status)
        - result_status: 1=성공, 2=벽/경계
        """
        x, y = pos
        
        # action: 0=stay, 1=up, 2=right, 3=down, 4=left
        if action == 0:
            return [x, y], 1  # stay는 항상 성공
        elif action == 1:
            nx, ny = x, y - 1
        elif action == 2:
            nx, ny = x + 1, y
        elif action == 3:
            nx, ny = x, y + 1
        elif action == 4:
            nx, ny = x - 1, y
        else:
            return [x, y], 0  # 잘못된 action은 0 처리
        
        # 경계 체크
        if nx < 0 or nx >= self.w or ny < 0 or ny >= self.h:
            return [x, y], 2  # 경계
        
        # 벽 체크
        if self.map_grid[ny][nx] == '#':
            return [x, y], 2  # 벽
        
        return [nx, ny], 1  # 성공
    
    def step(self, action_a: int, action_b: int, priority: str) -> Dict:
        """
        한 턴 처리 (충돌 포함)
        Returns: {
            'pos_a': [x, y],
            'pos_b': [x, y],
            'result_a': int,
            'result_b': int
        }
        """
        # 행동 적용 (잠정)
        new_pos_a, status_a = self.apply_action(self.pos_a, action_a)
        new_pos_b, status_b = self.apply_action(self.pos_b, action_b)
        
        # 충돌 체크
        collision = (new_pos_a == new_pos_b) and (new_pos_a != self.pos_a or new_pos_b != self.pos_b)
        
        if collision:
            # 둘 다 같은 칸으로 이동 시도
            if priority == "A":
                # A만 성공, B는 실패
                self.pos_a = new_pos_a
                status_a = 4  # 우선권으로 성공
                status_b = 3  # 충돌로 실패
            elif priority == "B":
                # B만 성공, A는 실패
                self.pos_b = new_pos_b
                status_a = 3  # 충돌로 실패
                status_b = 4  # 우선권으로 성공
            else:  # NONE
                # 둘 다 실패
                status_a = 3
                status_b = 3
        else:
            # 충돌 없음 - 정상 처리
            if status_a == 1:
                self.pos_a = new_pos_a
            if status_b == 1:
                self.pos_b = new_pos_b
        
        self.turn += 1
        
        return {
            'pos_a': self.pos_a[:],
            'pos_b': self.pos_b[:],
            'result_a': status_a,
            'result_b': status_b
        }
    
    def check_winner(self) -> Optional[str]:
        """승자 확인 (None=진행중, 'A'/'B'/'DRAW')"""
        a_at_goal = (self.pos_a[0], self.pos_a[1]) == self.goal
        b_at_goal = (self.pos_b[0], self.pos_b[1]) == self.goal
        
        if a_at_goal and b_at_goal:
            return "DRAW"
        elif a_at_goal:
            return "A"
        elif b_at_goal:
            return "B"
        
        if self.turn >= self.turn_limit:
            return "DRAW"
        
        return None

