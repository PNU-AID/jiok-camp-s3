"""
1v1 대결 실행 (스텁)
"""
from typing import Dict, List
from app.runner.process import AgentProcess
from app.game.protocol import send_ready, send_game_start, send_view, send_result, send_end
from app.game.rules import GameState, apply_actions
from app.game.replay import ReplayWriter
from app.settings import settings


async def run_duel(
    agent1_path: str,
    agent2_path: str,
    agent1_is_python: bool,
    agent2_is_python: bool,
    game_id: str
) -> Dict:
    """
    1v1 대결 실행
    
    Args:
        agent1_path: Agent 1 실행 파일
        agent2_path: Agent 2 실행 파일
        agent1_is_python: Agent 1이 Python인지
        agent2_is_python: Agent 2가 Python인지
        game_id: 게임 ID
    
    Returns:
        게임 결과 dict
    """
    # 에이전트 프로세스 생성
    agent1 = AgentProcess(agent1_path, agent1_is_python)
    agent2 = AgentProcess(agent2_path, agent2_is_python)
    
    # 리플레이 작성기
    replay = ReplayWriter(game_id)
    
    try:
        # 프로세스 시작
        await agent1.start()
        await agent2.start()
        
        # READY
        await send_ready(agent1)
        await send_ready(agent2)
        
        resp1 = await agent1.receive_message(timeout=settings.turn_timeout)
        resp2 = await agent2.receive_message(timeout=settings.turn_timeout)
        
        if not resp1 or not resp2:
            # 초기화 실패
            return {
                "game_id": game_id,
                "winner": 2 if not resp1 else 1,
                "result": "ERROR",
                "error": "Agent failed to respond to READY"
            }
        
        # 게임 상태 초기화
        game_state = GameState()
        
        # GAME_START
        await send_game_start(agent1, game_id, player_id=1, game_state=game_state)
        await send_game_start(agent2, game_id, player_id=2, game_state=game_state)
        
        # 리플레이 초기화
        replay.write_game_init(game_state)
        
        # 게임 루프
        for turn in range(1, settings.max_turns + 1):
            replay.write_turn_start(turn)
            
            # VIEW 전송
            await send_view(agent1, game_state, player_id=1, turn=turn)
            await send_view(agent2, game_state, player_id=2, turn=turn)
            
            # 액션 수신
            action1 = await agent1.receive_message(timeout=settings.turn_timeout)
            action2 = await agent2.receive_message(timeout=settings.turn_timeout)
            
            # 타임아웃 처리
            if not action1:
                action1 = {"type": "ACTION", "action": "PASS"}
            if not action2:
                action2 = {"type": "ACTION", "action": "PASS"}
            
            # 액션 기록
            replay.write_action(1, action1.get("action", "PASS"), turn)
            replay.write_action(2, action2.get("action", "PASS"), turn)
            
            # 액션 적용
            apply_actions(game_state, action1, action2)
            
            # 상태 업데이트 기록
            replay.write_state_update(game_state, turn)
            replay.write_turn_end(turn)
            
            # 승리 조건 확인
            winner = game_state.check_winner()
            if winner != 0:
                break
        
        # 최종 승자 결정
        winner = game_state.check_winner()
        if winner == 0:
            # 무승부 또는 남은 HP로 결정
            winner = 1 if game_state.player1_hp > game_state.player2_hp else (2 if game_state.player2_hp > game_state.player1_hp else 0)
        
        # RESULT 전송
        await send_result(agent1, winner, player_id=1)
        await send_result(agent2, winner, player_id=2)
        
        # END 전송
        await send_end(agent1)
        await send_end(agent2)
        
        # 리플레이 종료
        replay.write_game_end(winner, game_state.turn)
        replay.save(settings.replay_dir)
        
        return {
            "game_id": game_id,
            "winner": winner,
            "result": "WIN" if winner != 0 else "DRAW",
            "total_turns": game_state.turn,
            "player1_hp": game_state.player1_hp,
            "player2_hp": game_state.player2_hp
        }
    
    finally:
        # 프로세스 종료
        agent1.terminate()
        agent2.terminate()

