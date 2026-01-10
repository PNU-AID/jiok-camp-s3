"""
샘플 AI: 기본 (항상 STAY)
STDIO v1.2 프로토콜 준수
"""
import sys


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
            print("0", flush=True)  # 베팅 안 함
        
        elif cmd == "GAME_START":
            # GAME_START s
            print("ok", flush=True)
        
        elif cmd == "VIEW":
            # VIEW t r
            # 다음 (2r+1) 줄은 패치
            t = int(parts[1])
            r = int(parts[2])
            
            # 패치 읽기
            for _ in range(2 * r + 1):
                sys.stdin.readline()
            
            # 행동: 0 (STAY)
            print("0", flush=True)
        
        elif cmd == "RESULT":
            # RESULT s k=v ...
            print("ok", flush=True)
        
        elif cmd == "END":
            # END r
            print("bye", flush=True)
            break


if __name__ == "__main__":
    main()

