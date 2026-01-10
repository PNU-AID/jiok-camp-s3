"""
게임 엔진 코어: 전체 게임 진행 로직
"""
import os
import time
from typing import Dict, Tuple
from .world import GameWorld
from .runner import AIRunner
from .protocol import ProtocolHandler
from .replay import ReplayWriter


def run_game(job: dict, ai_path_a: str, ai_path_b: str, workdir: str) -> Dict:
    """
    게임 실행
    
    Args:
        job: {
            'id': int,
            'seed': int,
            'params': {
                'action_timeout_ms': int,
                'turn_limit': int,
                'vision_r': int,
                'w': int,
                'h': int,
                'budget_a': int,
                'budget_b': int
            }
        }
        ai_path_a: Player A의 main.py/main.cpp 경로
        ai_path_b: Player B의 main.py/main.cpp 경로
        workdir: 작업 디렉토리 (로그/리플레이 저장)
    
    Returns: {
        'winner': 'A'|'B'|'DRAW',
        'reason': str,
        'turns': int,
        'replay_path': str
    }
    """
    job_id = job['id']
    seed = job['seed']
    params = job.get('params', {})
    
    # 파라미터
    action_timeout_ms = params.get('action_timeout_ms', 300)
    turn_limit = params.get('turn_limit', 100)
    vision_r = params.get('vision_r', 2)
    w = params.get('w', 15)
    h = params.get('h', 15)
    budget_a = params.get('budget_a', 100)
    budget_b = params.get('budget_b', 100)
    
    print(f"[Engine] Starting game {job_id}, seed={seed}")
    
    # 디렉토리 생성
    replay_dir = os.path.join(workdir, "replays", f"job_{job_id}")
    log_dir = os.path.join(workdir, "logs")
    os.makedirs(replay_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)
    
    replay_path = os.path.join(replay_dir, "replay.jsonl")
    
    # 월드 생성
    world = GameWorld(seed=seed, w=w, h=h, vision_r=vision_r, turn_limit=turn_limit)
    
    # Replay 작성 시작
    replay = ReplayWriter(replay_path)
    replay.write_start(
        seed=seed,
        w=w,
        h=h,
        map_grid=world.map_grid,
        start_a=world.start_a,
        start_b=world.start_b,
        goal=list(world.goal),
        vision_r=vision_r,
        turn_limit=turn_limit,
        game_no=job_id,
        budget_a=budget_a,
        budget_b=budget_b
    )
    
    # AI 프로세스 시작
    runner_a = AIRunner(ai_path_a, "A", log_dir, job_id)
    runner_b = AIRunner(ai_path_b, "B", log_dir, job_id)
    
    if not runner_a.start():
        replay.write_end(winner="B", reason="CRASH", turns=0)
        replay.close()
        return {'winner': 'B', 'reason': 'CRASH', 'turns': 0, 'replay_path': replay_path}
    
    if not runner_b.start():
        runner_a.terminate()
        replay.write_end(winner="A", reason="CRASH", turns=0)
        replay.close()
        return {'winner': 'A', 'reason': 'CRASH', 'turns': 0, 'replay_path': replay_path}
    
    # 프로토콜 핸들러
    proto_a = ProtocolHandler(runner_a, action_timeout_ms)
    proto_b = ProtocolHandler(runner_b, action_timeout_ms)
    
    try:
        # READY
        success_a, timeout_a = proto_a.send_ready(timeout=1.0)
        success_b, timeout_b = proto_b.send_ready(timeout=1.0)
        
        if not success_a or not success_b:
            winner = "B" if not success_a else "A"
            replay.write_end(winner=winner, reason="INVALID_IO", turns=0)
            return {'winner': winner, 'reason': 'INVALID_IO', 'turns': 0, 'replay_path': replay_path}
        
        # BET
        bid_a, timeout_a = proto_a.send_bet(budget_a, budget_b, timeout=1.0)
        bid_b, timeout_b = proto_b.send_bet(budget_b, budget_a, timeout=1.0)
        
        # 우선권 결정
        if bid_a > bid_b:
            priority = "A"
            s_value = 0
        elif bid_b > bid_a:
            priority = "B"
            s_value = 1
        else:
            priority = "NONE"
            s_value = 2
        
        replay.write_bet(bid_a=bid_a, bid_b=bid_b, priority=priority, s=s_value)
        
        # GAME_START
        proto_a.send_game_start(s_value, timeout=1.0)
        proto_b.send_game_start(s_value, timeout=1.0)
        
        # 게임 루프
        winner = None
        reason = "GOAL"
        
        for turn in range(turn_limit):
            # VIEW 패치 생성
            view_a = world.get_view_patch(world.pos_a, world.pos_b)
            view_b = world.get_view_patch(world.pos_b, world.pos_a)
            
            # VIEW 전송 및 행동 받기
            action_a, timeout_a = proto_a.send_view(turn, vision_r, view_a)
            action_b, timeout_b = proto_b.send_view(turn, vision_r, view_b)
            
            # 턴 처리
            step_result = world.step(action_a, action_b, priority)
            
            # RESULT 전송
            proto_a.send_result(step_result['result_a'])
            proto_b.send_result(step_result['result_b'])
            
            # Replay 기록
            replay.write_turn(
                t=turn,
                a_data={
                    'action': action_a,
                    'result_s': step_result['result_a'],
                    'pos': step_result['pos_a'],
                    'timeout': timeout_a,
                    'view': view_a
                },
                b_data={
                    'action': action_b,
                    'result_s': step_result['result_b'],
                    'pos': step_result['pos_b'],
                    'timeout': timeout_b,
                    'view': view_b
                }
            )
            
            # 승자 확인
            winner = world.check_winner()
            if winner:
                if world.turn >= turn_limit:
                    reason = "TURN_LIMIT"
                else:
                    reason = "GOAL"
                break
        
        if not winner:
            winner = "DRAW"
            reason = "TURN_LIMIT"
        
        # END 전송
        result_a = 1 if winner == "A" else (0 if winner == "DRAW" else -1)
        result_b = 1 if winner == "B" else (0 if winner == "DRAW" else -1)
        proto_a.send_end(result_a, timeout=1.0)
        proto_b.send_end(result_b, timeout=1.0)
        
        # Replay 종료
        replay.write_end(winner=winner, reason=reason, turns=world.turn)
        
        print(f"[Engine] Game {job_id} finished: {winner} ({reason}) in {world.turn} turns")
        
        return {
            'winner': winner,
            'reason': reason,
            'turns': world.turn,
            'replay_path': replay_path
        }
    
    except Exception as e:
        print(f"[Engine] Error in game {job_id}: {e}")
        replay.write_end(winner="DRAW", reason="INTERNAL_ERROR", turns=world.turn)
        return {
            'winner': 'DRAW',
            'reason': 'INTERNAL_ERROR',
            'turns': world.turn,
            'replay_path': replay_path
        }
    
    finally:
        # 프로세스 종료
        runner_a.terminate()
        runner_b.terminate()
        replay.close()


# 테스트용 메인
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python -m app.game.engine_core <ai_path_a> <ai_path_b>")
        sys.exit(1)
    
    ai_a = sys.argv[1]
    ai_b = sys.argv[2]
    
    # 테스트 job
    test_job = {
        'id': 9999,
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
    
    result = run_game(test_job, ai_a, ai_b, workdir)
    print(f"\n=== GAME RESULT ===")
    print(f"Winner: {result['winner']}")
    print(f"Reason: {result['reason']}")
    print(f"Turns: {result['turns']}")
    print(f"Replay: {result['replay_path']}")

