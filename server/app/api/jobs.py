"""
Job Queue API (Engine 전용, MVP)
"""
from fastapi import APIRouter, HTTPException, Header, UploadFile, File, Form
from typing import Optional
from datetime import datetime
import os
import aiofiles
from app.storage.json_db import db

router = APIRouter()

ENGINE_TOKEN = "dev-engine-token"

def verify_engine_token(x_engine_token: Optional[str] = Header(None)):
    """Engine 토큰 검증"""
    if x_engine_token != ENGINE_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid engine token")

@router.post("/claim")
async def claim_job(x_engine_token: Optional[str] = Header(None)):
    """Job 가져오기 (Engine 전용)"""
    verify_engine_token(x_engine_token)
    
    # PENDING 상태 job 찾기
    jobs = db.find_many("jobs.json", status="PENDING")
    if not jobs:
        return {"job": None}
    
    # 첫 번째 job claim
    job = jobs[0]
    db.update("jobs.json", job["id"], {
        "status": "RUNNING",
        "started_at": datetime.utcnow().isoformat(),
        "lease_owner": "engine-worker"
    })
    
    # 제출 정보 포함
    submission = db.find_one("submissions.json", id=job["submission_id"])
    
    return {
        "job": {
            "id": job["id"],
            "type": job["type"],
            "submission_id": job["submission_id"],
            "seed": job["seed"],
            "file_path": submission.get("file_path") if submission else None,
            "language": submission.get("language") if submission else None
        }
    }

@router.post("/{job_id}/complete")
async def complete_job(
    job_id: int,
    result: str = Form(...),
    turns: int = Form(...),
    replay: UploadFile = File(...),
    x_engine_token: Optional[str] = Header(None)
):
    """Job 완료 (Engine 전용)"""
    verify_engine_token(x_engine_token)
    
    # Job 확인
    job = db.find_one("jobs.json", id=job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Replay 저장 (MVP: game_id == job_id)
    game_id = job_id
    replay_dir = f"./data/replays/game_{game_id}"
    os.makedirs(replay_dir, exist_ok=True)
    
    replay_path = os.path.join(replay_dir, "replay.jsonl")
    content = await replay.read()
    
    async with aiofiles.open(replay_path, "wb") as f:
        await f.write(content)
    
    # Game 기록 생성
    game = db.insert("games.json", {
        "job_id": job_id,
        "submission_id": job["submission_id"],
        "result": result,
        "turns": turns,
        "replay_path": replay_path
    })
    
    # Job 완료
    db.update("jobs.json", job_id, {
        "status": "DONE",
        "finished_at": datetime.utcnow().isoformat()
    })
    
    return {"success": True, "game_id": game["id"]}
