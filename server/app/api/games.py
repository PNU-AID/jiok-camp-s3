"""
게임 결과 및 리플레이 API (MVP)
"""
from fastapi import APIRouter, HTTPException, Cookie
from fastapi.responses import FileResponse
from typing import Optional
import os
from app.storage.json_db import db
from app.services.session_simple import get_session

router = APIRouter()

async def require_auth(sid: Optional[str] = Cookie(None)):
    """인증 필수"""
    if not sid:
        print("[AUTH] No session cookie")
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session = get_session(sid)
    if not session:
        print(f"[AUTH] Session not found: {sid[:10] if sid else 'None'}...")
        raise HTTPException(status_code=401, detail="Session expired")
    
    user = db.find_one("users.json", id=session["user_id"])
    if not user:
        print(f"[AUTH] User not found: {session['user_id']}")
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

@router.get("/games")
async def get_games(sid: Optional[str] = Cookie(None)):
    """게임 목록"""
    print(f"[/games] Checking auth, sid: {sid[:10] if sid else 'None'}...")
    user = await require_auth(sid)
    team_id = user.get("team_id", 1)
    print(f"[/games] User: {user.get('username')}, Team: {team_id}")
    
    # 내 팀의 제출 ID 목록
    submissions = db.find_many("submissions.json", team_id=team_id)
    submission_ids = [s["id"] for s in submissions]
    print(f"[/games] Team submission IDs: {submission_ids}")
    
    # 내 제출이 포함된 게임
    all_games = db.find_all("games.json")
    my_games = [g for g in all_games if g.get("submission_id") in submission_ids]
    my_games.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    print(f"[/games] Found {len(my_games)} games")
    
    return my_games

@router.get("/replays/{game_id}")
async def get_replay(game_id: int, sid: Optional[str] = Cookie(None)):
    """리플레이 다운로드"""
    user = await require_auth(sid)
    team_id = user.get("team_id", 1)
    
    # 게임 확인
    game = db.find_one("games.json", id=game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    # 권한 확인 (내 팀의 게임인지)
    submission = db.find_one("submissions.json", id=game["submission_id"])
    if not submission or submission.get("team_id") != team_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # 리플레이 파일 반환
    replay_path = game.get("replay_path")
    if not replay_path or not os.path.exists(replay_path):
        raise HTTPException(status_code=404, detail="Replay not found")
    
    return FileResponse(
        replay_path,
        media_type="application/jsonl",
        filename=f"game_{game_id}.jsonl"
    )

