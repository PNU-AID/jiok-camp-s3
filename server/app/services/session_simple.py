"""
메모리 기반 세션 관리 (MVP용)
"""
import secrets
from datetime import datetime, timedelta
from typing import Dict, Optional

# 메모리 세션 저장소 (서버 재시작 시 초기화됨)
sessions: Dict[str, Dict] = {}

SESSION_EXPIRE_HOURS = 24

def create_session(user_id: int) -> str:
    """세션 생성"""
    session_token = secrets.token_urlsafe(32)
    sessions[session_token] = {
        "user_id": user_id,
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(hours=SESSION_EXPIRE_HOURS)
    }
    return session_token

def get_session(session_token: str) -> Optional[Dict]:
    """세션 조회"""
    session = sessions.get(session_token)
    if not session:
        return None
    
    # 만료 확인
    if datetime.utcnow() > session["expires_at"]:
        del sessions[session_token]
        return None
    
    return session

def delete_session(session_token: str):
    """세션 삭제"""
    if session_token in sessions:
        del sessions[session_token]

def cleanup_expired_sessions():
    """만료된 세션 정리"""
    now = datetime.utcnow()
    expired = [k for k, v in sessions.items() if now > v["expires_at"]]
    for token in expired:
        del sessions[token]

