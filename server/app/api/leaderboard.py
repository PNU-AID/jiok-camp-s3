"""
리더보드 API (스텁)
"""
from fastapi import APIRouter
from typing import List
from app.schemas.dto import LeaderboardEntry

router = APIRouter()


@router.get("", response_model=List[LeaderboardEntry])
async def get_leaderboard():
    """
    순위 조회 (스텁)
    TODO: 실제 DB에서 순위 계산 및 조회
    """
    return [
        LeaderboardEntry(
            rank=1,
            username="user1",
            display_name="User One",
            score=1500.0,
            wins=15,
            losses=3,
            draws=2,
            total_games=20,
            submission_id="sub-001",
            language="python",
            last_updated="2026-01-08T10:00:00Z"
        ),
        LeaderboardEntry(
            rank=2,
            username="user2",
            display_name="User Two",
            score=1450.0,
            wins=14,
            losses=4,
            draws=2,
            total_games=20,
            submission_id="sub-010",
            language="cpp",
            last_updated="2026-01-08T09:30:00Z"
        ),
        LeaderboardEntry(
            rank=3,
            username="user3",
            display_name="User Three",
            score=1400.0,
            wins=13,
            losses=5,
            draws=2,
            total_games=20,
            submission_id="sub-020",
            language="python",
            last_updated="2026-01-07T18:00:00Z"
        ),
    ]

