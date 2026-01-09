"""
샘플 AI: 랜덤 이동
STDIO v1.2 프로토콜 준수
"""
import sys
import random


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
            # 랜덤 베팅 (0 ~ min(a, 10))
            g = int(parts[1])
            a = int(parts[2])
            b = int(parts[3])
            bid = random.randint(0, min(a, 10))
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
            
            # 랜덤 행동 (0~4)
            action = random.randint(0, 4)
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

