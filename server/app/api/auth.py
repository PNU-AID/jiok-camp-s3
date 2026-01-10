"""
인증 API (MVP - 메모리 세션)
"""
from fastapi import APIRouter, HTTPException, Response, Request, Cookie, Form
from typing import Optional
from app.storage.json_db import db
from app.services.session_simple import create_session, get_session, delete_session

router = APIRouter()

@router.post("/login")
async def login(
    response: Response,
    username: str = Form(...),
    password: str = Form(...)
):
    """로그인 (세션 쿠키 발급)"""
    print(f"[LOGIN] Attempting login: {username}")
    
    # 사용자 검증
    user = db.find_one("users.json", username=username)
    
    if not user or user.get("password") != password:
        print(f"[LOGIN] Failed: Invalid credentials for {username}")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not user.get("is_active", True):
        print(f"[LOGIN] Failed: User {username} is inactive")
        raise HTTPException(status_code=403, detail="User inactive")
    
    # 세션 생성
    session_token = create_session(user["id"])
    print(f"[LOGIN] Success: {username}, session: {session_token[:10]}...")
    
    # 쿠키 설정
    response.set_cookie(
        key="sid",
        value=session_token,
        httponly=True,
        samesite="lax",
        secure=False,  # 개발 환경
        max_age=86400,  # 24시간
        path="/"
    )
    
    return {
        "success": True,
        "user": {
            "id": user["id"],
            "username": user["username"],
            "role": user.get("role", "MEMBER"),
            "team_id": user.get("team_id")
        }
    }

@router.post("/logout")
async def logout(response: Response, sid: Optional[str] = Cookie(None)):
    """로그아웃"""
    if sid:
        delete_session(sid)
    
    response.delete_cookie(key="sid", path="/")
    return {"success": True, "message": "Logged out"}

@router.get("/me")
async def get_me(sid: Optional[str] = Cookie(None)):
    """현재 사용자 정보"""
    print(f"[/me] Cookie sid: {sid[:10] if sid else 'None'}...")
    
    if not sid:
        print("[/me] No cookie found")
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session = get_session(sid)
    if not session:
        print(f"[/me] Session not found for: {sid[:10]}...")
        raise HTTPException(status_code=401, detail="Session expired")
    
    user = db.find_one("users.json", id=session["user_id"])
    if not user:
        print(f"[/me] User not found: {session['user_id']}")
        raise HTTPException(status_code=401, detail="User not found")
    
    print(f"[/me] Success: {user['username']}")
    return {
        "id": user["id"],
        "username": user["username"],
        "role": user.get("role", "MEMBER"),
        "team_id": user.get("team_id")
    }
