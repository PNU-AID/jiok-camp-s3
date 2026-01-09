"""
STDIO v1.2 프로토콜 인터페이스
"""
from app.runner.process import AgentProcess
from app.game.rules import GameState


async def send_ready(agent: AgentProcess):
    """READY 메시지 전송"""
    await agent.send_message({"type": "READY"})


async def send_game_start(agent: AgentProcess, game_id: str, player_id: int, game_state: GameState):
    """GAME_START 메시지 전송"""
    await agent.send_message({
        "type": "GAME_START",
        "game_id": game_id,
        "player_id": player_id,
        "map_width": game_state.map_width,
        "map_height": game_state.map_height,
        "max_turns": game_state.max_turns
    })


async def send_view(agent: AgentProcess, game_state: GameState, player_id: int, turn: int):
    """VIEW 메시지 전송"""
    # TODO: 플레이어 관점에서 보이는 정보만 전송
    pos = game_state.player1_pos if player_id == 1 else game_state.player2_pos
    hp = game_state.player1_hp if player_id == 1 else game_state.player2_hp
    
    enemy_pos = game_state.player2_pos if player_id == 1 else game_state.player1_pos
    enemy_hp = game_state.player2_hp if player_id == 1 else game_state.player1_hp
    
    await agent.send_message({
        "type": "VIEW",
        "turn": turn,
        "player_id": player_id,
        "hp": hp,
        "position": {"x": pos[0], "y": pos[1]},
        "map": game_state.game_map,
        "enemies": [
            {
                "id": 3 - player_id,
                "hp": enemy_hp,
                "position": {"x": enemy_pos[0], "y": enemy_pos[1]}
            }
        ]
    })


async def send_result(agent: AgentProcess, winner: int, player_id: int):
    """RESULT 메시지 전송"""
    result = "WIN" if winner == player_id else ("LOSE" if winner != 0 else "DRAW")
    
    await agent.send_message({
        "type": "RESULT",
        "winner": winner,
        "result": result
    })


async def send_end(agent: AgentProcess):
    """END 메시지 전송"""
    await agent.send_message({"type": "END"})

