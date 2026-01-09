"""
맵 생성 (스텁)
"""
import random
from typing import List


def generate_map(width: int = 10, height: int = 10, wall_density: float = 0.1) -> List[List[int]]:
    """
    게임 맵 생성
    
    Args:
        width: 맵 너비
        height: 맵 높이
        wall_density: 벽 밀도 (0.0 ~ 1.0)
    
    Returns:
        2D 맵 배열 (0: 빈 공간, 1: 벽)
    """
    game_map = [[0 for _ in range(width)] for _ in range(height)]
    
    # 랜덤 벽 생성
    for y in range(height):
        for x in range(width):
            if random.random() < wall_density:
                game_map[y][x] = 1
    
    # TODO: 플레이어 시작 위치 확보
    # TODO: 맵 대칭성 보장 (공정성)
    # TODO: 도달 가능성 검증
    
    return game_map


def get_spawn_positions(game_map: List[List[int]]) -> tuple:
    """
    플레이어 스폰 위치 결정 (스텁)
    
    Returns:
        (player1_pos, player2_pos) - 각각 (x, y) 튜플
    """
    height = len(game_map)
    width = len(game_map[0]) if height > 0 else 0
    
    # TODO: 실제로는 맵에서 유효한 위치 찾기
    # 일단 좌측 하단 vs 우측 상단
    return (1, height - 2), (width - 2, 1)

