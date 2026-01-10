"""
로컬 게임 테스트 스크립트
샘플 AI끼리 대결시켜서 엔진 동작 확인
"""
import os
import sys

# app 모듈 import를 위해 경로 추가
sys.path.insert(0, os.path.dirname(__file__))

from app.game.engine_core import run_game


def main():
    print("=" * 60)
    print("Local Game Test")
    print("=" * 60)
    
    # 샘플 AI 경로
    ai_path_a = os.path.join("app", "sample_ai", "goal_seeker.py")
    ai_path_b = os.path.join("app", "sample_ai", "random_walk.py")
    
    print(f"Player A: {ai_path_a}")
    print(f"Player B: {ai_path_b}")
    print()
    
    # 테스트 job
    test_job = {
        'id': 99999,
        'seed': 12345,
        'params': {
            'action_timeout_ms': 300,
            'turn_limit': 100,
            'vision_r': 2,
            'w': 15,
            'h': 15,
            'budget_a': 100,
            'budget_b': 100
        }
    }
    
    workdir = "./data"
    
    # 게임 실행
    print("Starting game...")
    print("-" * 60)
    result = run_game(test_job, ai_path_a, ai_path_b, workdir)
    
    # 결과 출력
    print("-" * 60)
    print("\n=== GAME RESULT ===")
    print(f"Winner: {result['winner']}")
    print(f"Reason: {result['reason']}")
    print(f"Turns: {result['turns']}")
    print(f"Replay: {result['replay_path']}")
    print()
    
    # Replay 파일 확인
    if os.path.exists(result['replay_path']):
        print(f"✅ Replay file created successfully!")
        print(f"   Size: {os.path.getsize(result['replay_path'])} bytes")
        
        # 첫 3줄 출력
        print("\nFirst 3 lines of replay:")
        with open(result['replay_path'], 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if i >= 3:
                    break
                print(f"  {line.strip()[:80]}...")
    else:
        print(f"❌ Replay file not found!")


if __name__ == "__main__":
    main()

