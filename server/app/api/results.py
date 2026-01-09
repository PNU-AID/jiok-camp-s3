"""
결과/리플레이 API (스텁)
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os
from app.settings import settings

router = APIRouter()


@router.get("/{game_id}")
async def get_replay(game_id: str):
    """
    리플레이 다운로드/조회 (스텁)
    TODO: 실제 리플레이 파일 반환
    """
    replay_path = os.path.join(settings.replays_dir, f"{game_id}.jsonl")
    
    # TODO: 실제 리플레이 파일이 있는지 확인
    if not os.path.exists(replay_path):
        # 스텁: 더미 데이터 반환
        return {
            "game_id": game_id,
            "status": "not_found",
            "message": "Replay not found (stub data)",
            "stub": True
        }
    
    return FileResponse(
        replay_path,
        media_type="application/jsonl",
        filename=f"{game_id}.jsonl"
    )


@router.get("/{game_id}/metadata")
async def get_replay_metadata(game_id: str):
    """
    리플레이 메타데이터 조회 (스텁)
    """
    return {
        "game_id": game_id,
        "players": [
            {"id": 1, "name": "Agent1", "submission_id": "sub-001"},
            {"id": 2, "name": "Agent2", "submission_id": "sub-002"}
        ],
        "winner": 1,
        "total_turns": 45,
        "created_at": "2026-01-08T10:05:00Z"
    }

