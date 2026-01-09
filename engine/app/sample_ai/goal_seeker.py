"""
샘플 AI: 골을 찾아가는 AI (간단한 BFS)
STDIO v1.2 프로토콜 준수
"""
import sys
from collections import deque


def bfs_to_goal(patch, r):
    """
    패치에서 'G' (골)를 찾아가는 최단 경로의 첫 행동 결정
    패치 중심은 'S' (본인)
    """
    size = 2 * r + 1
    center = r
    
    # 골 찾기
    goal_pos = None
    for y in range(size):
        for x in range(size):
            if patch[y][x] == 'G':
                goal_pos = (x, y)
                break
        if goal_pos:
            break
    
    if not goal_pos:
        # 골이 안 보이면 랜덤
        import random
        return random.randint(0, 4)
    
    # BFS로 최단 경로 찾기
    queue = deque([(center, center, [])])
    visited = {(center, center)}
    
    while queue:
        x, y, path = queue.popleft()
        
        if (x, y) == goal_pos:
            # 경로를 찾았으면 첫 행동 반환
            if path:
                return path[0]
            else:
                return 0  # 이미 골에 있음 (불가능하지만)
        
        # 4방향 탐색
        for action, (dx, dy) in enumerate([(0, 0), (0, -1), (1, 0), (0, 1), (-1, 0)], start=0):
            if action == 0:
                continue  # STAY는 탐색 안 함
            
            nx, ny = x + dx, y + dy
            
            if 0 <= nx < size and 0 <= ny < size and (nx, ny) not in visited:
                cell = patch[ny][nx]
                if cell in '.GSE':  # 이동 가능
                    visited.add((nx, ny))
                    queue.append((nx, ny, path + [action]))
    
    # 경로를 못 찾으면 STAY
    return 0


def main():
    while True:
        line = sys.stdin.readline().strip()
        
        if not line:
            break
        
        parts = line.split()
        cmd = parts[0]
        
        if cmd == "READY":
            print("ok", flush=True)
        
        elif cmd == "BET":
            # BET g a b
            # 중간 정도 베팅
            g = int(parts[1])
            a = int(parts[2])
            b = int(parts[3])
            bid = min(a // 2, 50)
            print(bid, flush=True)
        
        elif cmd == "GAME_START":
            # GAME_START s
            print("ok", flush=True)
        
        elif cmd == "VIEW":
            # VIEW t r
            t = int(parts[1])
            r = int(parts[2])
            
            # 패치 읽기
            patch = []
            for _ in range(2 * r + 1):
                patch.append(sys.stdin.readline().strip())
            
            # 골을 향한 행동 결정
            action = bfs_to_goal(patch, r)
            print(action, flush=True)
        
        elif cmd == "RESULT":
            # RESULT s k=v ...
            print("ok", flush=True)
        
        elif cmd == "END":
            # END r
            print("bye", flush=True)
            break


if __name__ == "__main__":
    main()

