"""
제출 관리 API (MVP)
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Cookie
from typing import Optional
import os
import aiofiles
import random
from datetime import datetime
from app.storage.json_db import db
from app.services.session_simple import get_session

router = APIRouter()

async def require_auth(sid: Optional[str] = Cookie(None)):
    """인증 필수"""
    print(f"[AUTH] Checking auth, sid: {sid[:10] if sid else 'None'}...")
    
    if not sid:
        print("[AUTH] No session cookie")
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session = get_session(sid)
    if not session:
        print(f"[AUTH] Session not found or expired: {sid[:10]}...")
        raise HTTPException(status_code=401, detail="Session expired")
    
    user = db.find_one("users.json", id=session["user_id"])
    if not user:
        print(f"[AUTH] User not found: {session['user_id']}")
        raise HTTPException(status_code=401, detail="User not found")
    
    print(f"[AUTH] Success: {user['username']}")
    return user

@router.post("")
async def submit_code(
    language: str = Form(...),
    file: UploadFile = File(...),
    sid: Optional[str] = Cookie(None)
):
    """코드 제출"""
    user = await require_auth(sid)
    team_id = user.get("team_id", 1)
    
    # 파일명 검증
    if language == "python" and file.filename != "main.py":
        raise HTTPException(status_code=400, detail="Python 제출은 main.py만 가능")
    elif language == "cpp" and file.filename != "main.cpp":
        raise HTTPException(status_code=400, detail="C++ 제출은 main.cpp만 가능")
    
    # 제출 생성
    submission = db.insert("submissions.json", {
        "team_id": team_id,
        "user_id": user["id"],
        "language": language.upper(),
        "filename": file.filename,
        "status": "UPLOADED"
    })
    
    # 파일 저장
    submission_dir = f"./data/submissions/team_{team_id}/sub_{submission['id']}"
    os.makedirs(submission_dir, exist_ok=True)
    
    file_path = os.path.join(submission_dir, file.filename)
    content = await file.read()
    
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)
    
    # 파일 경로 업데이트
    db.update("submissions.json", submission["id"], {"file_path": file_path})
    
    # 베이스라인 평가 Job 생성
    job = db.insert("jobs.json", {
        "type": "EVAL_BASELINE",
        "status": "PENDING",
        "submission_id": submission["id"],
        "seed": random.randint(0, 2**31-1),
        "lease_owner": None,
        "started_at": None,
        "finished_at": None
    })
    
    return {
        "success": True,
        "submission": submission,
        "job_id": job["id"]
    }

@router.get("")
async def get_submissions(sid: Optional[str] = Cookie(None)):
    """제출 목록"""
    user = await require_auth(sid)
    team_id = user.get("team_id", 1)
    
    submissions = db.find_many("submissions.json", team_id=team_id)
    submissions.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return submissions

@router.post("/{submission_id}/select-main")
async def select_main(submission_id: int, sid: Optional[str] = Cookie(None)):
    """메인 제출 선택"""
    user = await require_auth(sid)
    team_id = user.get("team_id", 1)
    
    # 제출 확인
    submission = db.find_one("submissions.json", id=submission_id, team_id=team_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    # 팀의 active_submission_id 업데이트
    db.update("teams.json", team_id, {"active_submission_id": submission_id})
    
    return {"success": True, "message": "Main submission updated"}
