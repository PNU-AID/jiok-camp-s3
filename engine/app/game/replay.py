"""
Replay JSONL 작성기
"""
import json
import os
from typing import Any, Dict, List


class ReplayWriter:
    """Replay v1.0 JSONL 작성"""
    
    def __init__(self, replay_path: str):
        self.replay_path = replay_path
        
        # 디렉토리 생성
        os.makedirs(os.path.dirname(replay_path), exist_ok=True)
        
        # 파일 초기화
        self.file = open(replay_path, 'w', encoding='utf-8')
    
    def write_start(self, seed: int, w: int, h: int, map_grid: List[str],
                    start_a: List[int], start_b: List[int], goal: List[int],
                    vision_r: int, turn_limit: int, game_no: int,
                    budget_a: int, budget_b: int):
        """START 이벤트"""
        event = {
            "v": 1,
            "type": "START",
            "seed": seed,
            "w": w,
            "h": h,
            "map": map_grid,
            "start_a": start_a,
            "start_b": start_b,
            "goal": goal,
            "vision_r": vision_r,
            "turn_limit": turn_limit,
            "game_no": game_no,
            "budget_a": budget_a,
            "budget_b": budget_b
        }
        self.file.write(json.dumps(event) + '\n')
        self.file.flush()
    
    def write_bet(self, bid_a: int, bid_b: int, priority: str, s: int):
        """BET 이벤트"""
        event = {
            "type": "BET",
            "bid_a": bid_a,
            "bid_b": bid_b,
            "priority": priority,
            "s": s
        }
        self.file.write(json.dumps(event) + '\n')
        self.file.flush()
    
    def write_turn(self, t: int, a_data: Dict, b_data: Dict):
        """
        TURN 이벤트
        a_data/b_data: {
            'action': int,
            'result_s': int,
            'pos': [x, y],
            'timeout': bool,
            'view': [str, ...]
        }
        """
        event = {
            "type": "TURN",
            "t": t,
            "a": a_data,
            "b": b_data
        }
        self.file.write(json.dumps(event) + '\n')
        self.file.flush()
    
    def write_end(self, winner: str, reason: str, turns: int):
        """END 이벤트"""
        event = {
            "type": "END",
            "winner": winner,
            "reason": reason,
            "turns": turns
        }
        self.file.write(json.dumps(event) + '\n')
        self.file.flush()
    
    def close(self):
        """파일 닫기"""
        if self.file:
            self.file.close()
