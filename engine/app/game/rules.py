"""
게임 규칙 (스텁)
TODO: 실제 게임 로직 구현
"""
from typing import Dict
from app.settings import settings


class GameState:
    """게임 상태"""
    
    def __init__(self):
        self.turn = 0
        self.map_width = settings.map_width
        self.map_height = settings.map_height
        self.max_turns = settings.max_turns
        
        # 플레이어 상태
        self.player1_hp = settings.initial_hp
        self.player2_hp = settings.initial_hp
        self.player1_pos = (1, self.map_height - 2)
        self.player2_pos = (self.map_width - 2, 1)
        
        # 맵 (TODO: 실제 맵 생성)
        self.game_map = [[0 for _ in range(self.map_width)] for _ in range(self.map_height)]
    
    def check_winner(self) -> int:
        """
        승자 확인
        
        Returns:
            0: 게임 진행 중, 1: Player 1 승리, 2: Player 2 승리
        """
        if self.player1_hp <= 0:
            return 2
        if self.player2_hp <= 0:
            return 1
        if self.turn >= self.max_turns:
            # 최대 턴 도달 시 남은 HP로 결정
            if self.player1_hp > self.player2_hp:
                return 1
            elif self.player2_hp > self.player1_hp:
                return 2
            else:
                return 0  # 무승부
        return 0


def apply_actions(game_state: GameState, action1: Dict, action2: Dict):
    """
    액션 적용 (스텁)
    TODO: 실제 게임 규칙에 따라 액션 처리
    
    Args:
        game_state: 현재 게임 상태
        action1: Player 1의 액션
        action2: Player 2의 액션
    """
    game_state.turn += 1
    
    # TODO: 실제 액션 처리
    # - 우선순위 정렬
    # - 이동 처리
    # - 공격 처리
    # - 충돌 처리
    # - HP 업데이트
    
    # 스텁: 매 턴마다 HP 1씩 감소 (테스트용)
    game_state.player1_hp -= 1
    game_state.player2_hp -= 1


def is_valid_action(game_state: GameState, player_id: int, action: Dict) -> bool:
    """
    액션 유효성 검사 (스텁)
    TODO: 실제 검증 로직
    """
    action_type = action.get("action", "")
    
    # TODO: 실제 검증
    # - 맵 범위 체크
    # - 벽 충돌 체크
    # - 공격 사거리 체크
    
    return True

