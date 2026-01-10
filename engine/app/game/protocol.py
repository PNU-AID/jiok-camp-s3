"""
STDIO 프로토콜 v1.2 핸들러
"""
from typing import Tuple, Optional, List
from .runner import AIRunner


class ProtocolHandler:
    """STDIO 프로토콜 통신"""
    
    def __init__(self, runner: AIRunner, action_timeout_ms: int = 300):
        self.runner = runner
        self.action_timeout = action_timeout_ms / 1000.0  # 초 단위로 변환
    
    def send_ready(self, timeout: float = 1.0) -> Tuple[bool, bool]:
        """
        READY 핸들러
        Returns: (success, is_timeout)
        """
        self.runner.write_line("READY")
        response, timed_out = self.runner.read_line(timeout)
        
        if timed_out:
            return False, True
        
        if response == "ok":
            return True, False
        else:
            return False, False
    
    def send_bet(self, budget: int, opponent_budget: int, timeout: float = 1.0) -> Tuple[int, bool]:
        """
        BET 핸들러
        Returns: (bid, is_timeout)
        """
        self.runner.write_line(f"BET {budget} {opponent_budget} {budget}")
        response, timed_out = self.runner.read_line(timeout)
        
        if timed_out:
            return 0, True
        
        try:
            bid = int(response)
            # 검증: 0 <= bid <= budget
            if 0 <= bid <= budget:
                return bid, False
            else:
                return 0, False  # 잘못된 값은 0으로
        except:
            return 0, False
    
    def send_game_start(self, s: int, timeout: float = 1.0) -> Tuple[bool, bool]:
        """
        GAME_START 핸들러
        Returns: (success, is_timeout)
        """
        self.runner.write_line(f"GAME_START {s}")
        response, timed_out = self.runner.read_line(timeout)
        
        if timed_out:
            return False, True
        
        if response == "ok":
            return True, False
        else:
            return False, False
    
    def send_view(self, turn: int, vision_r: int, view_patch: List[str]) -> Tuple[int, bool]:
        """
        VIEW 핸들러
        Returns: (action, is_timeout)
        """
        # "VIEW t r" 전송
        self.runner.write_line(f"VIEW {turn} {vision_r}")
        
        # 패치 전송 (2r+1 줄)
        for line in view_patch:
            self.runner.write_line(line)
        
        # 응답 대기 (action)
        response, timed_out = self.runner.read_line(self.action_timeout)
        
        if timed_out:
            return 0, True  # timeout => STAY
        
        try:
            action = int(response)
            if 0 <= action <= 4:
                return action, False
            else:
                return 0, False  # 잘못된 값은 0
        except:
            return 0, False
    
    def send_result(self, s: int, extra_params: dict = None) -> Tuple[bool, bool]:
        """
        RESULT 핸들러
        Returns: (success, is_timeout)
        """
        # "RESULT s k=v ..."
        line = f"RESULT {s}"
        if extra_params:
            for k, v in extra_params.items():
                line += f" {k}={v}"
        
        self.runner.write_line(line)
        response, timed_out = self.runner.read_line(1.0)
        
        if timed_out:
            return False, True
        
        if response == "ok":
            return True, False
        else:
            return False, False
    
    def send_end(self, result: int, timeout: float = 1.0) -> Tuple[bool, bool]:
        """
        END 핸들러
        Returns: (success, is_timeout)
        """
        self.runner.write_line(f"END {result}")
        response, timed_out = self.runner.read_line(timeout)
        
        if timed_out:
            return False, True
        
        if response == "bye":
            return True, False
        else:
            return False, False
