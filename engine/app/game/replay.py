"""
리플레이 작성 (JSONL 형식)
"""
import json
import os
from datetime import datetime
from typing import List
from app.game.rules import GameState


class ReplayWriter:
    """리플레이 작성기"""
    
    def __init__(self, game_id: str):
        self.game_id = game_id
        self.events: List[dict] = []
    
    def _add_event(self, event: dict):
        """이벤트 추가 (타임스탬프 자동 추가)"""
        event["timestamp"] = datetime.utcnow().isoformat() + "Z"
        self.events.append(event)
    
    def write_game_init(self, game_state: GameState):
        """GAME_INIT 이벤트"""
        self._add_event({
            "event": "GAME_INIT",
            "game_id": self.game_id,
            "players": [
                {"id": 1, "name": "Agent1", "submission_id": "sub-001"},
                {"id": 2, "name": "Agent2", "submission_id": "sub-002"}
            ],
            "map": {
                "width": game_state.map_width,
                "height": game_state.map_height,
                "tiles": game_state.game_map
            },
            "config": {
                "max_turns": game_state.max_turns,
                "turn_timeout": 1.0
            }
        })
    
    def write_turn_start(self, turn: int):
        """TURN_START 이벤트"""
        self._add_event({
            "event": "TURN_START",
            "turn": turn
        })
    
    def write_action(self, player_id: int, action: str, turn: int, params: dict = None):
        """ACTION 이벤트"""
        self._add_event({
            "event": "ACTION",
            "turn": turn,
            "player_id": player_id,
            "action": action,
            "params": params or {}
        })
    
    def write_state_update(self, game_state: GameState, turn: int):
        """STATE_UPDATE 이벤트"""
        self._add_event({
            "event": "STATE_UPDATE",
            "turn": turn,
            "players": [
                {
                    "id": 1,
                    "hp": game_state.player1_hp,
                    "position": {"x": game_state.player1_pos[0], "y": game_state.player1_pos[1]}
                },
                {
                    "id": 2,
                    "hp": game_state.player2_hp,
                    "position": {"x": game_state.player2_pos[0], "y": game_state.player2_pos[1]}
                }
            ]
        })
    
    def write_turn_end(self, turn: int):
        """TURN_END 이벤트"""
        self._add_event({
            "event": "TURN_END",
            "turn": turn
        })
    
    def write_game_end(self, winner: int, total_turns: int):
        """GAME_END 이벤트"""
        result = "WIN" if winner != 0 else "DRAW"
        
        self._add_event({
            "event": "GAME_END",
            "winner": winner,
            "result": result,
            "total_turns": total_turns
        })
    
    def save(self, replay_dir: str) -> str:
        """
        리플레이 저장 (JSONL 형식)
        
        Returns:
            저장된 파일 경로
        """
        os.makedirs(replay_dir, exist_ok=True)
        filepath = os.path.join(replay_dir, f"{self.game_id}.jsonl")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for event in self.events:
                f.write(json.dumps(event) + "\n")
        
        return filepath

