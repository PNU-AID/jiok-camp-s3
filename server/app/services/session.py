"""
세션 관리 서비스
세션 쿠키 기반 인증
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional
from app.database.connection import db
from app.settings import settings


class SessionService:
    """세션 관리"""
    
    @staticmethod
    def generate_session_token() -> str:
        """안전한 세션 토큰 생성"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def create_session(
        user_id: int,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> str:
        """
        새 세션 생성
        
        Returns:
            session_token
        """
        session_token = SessionService.generate_session_token()
        expires_at = datetime.utcnow() + timedelta(seconds=settings.session_max_age)
        
        db.execute(
            """
            INSERT INTO sessions (session_token, user_id, expires_at, ip_address, user_agent)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_token, user_id, expires_at, ip_address, user_agent)
        )
        
        return session_token
    
    @staticmethod
    def get_session(session_token: str) -> Optional[dict]:
        """
        세션 조회 (만료 확인 포함)
        
        Returns:
            session dict 또는 None
        """
        session = db.fetchone(
            """
            SELECT * FROM sessions
            WHERE session_token = ? AND expires_at > ?
            """,
            (session_token, datetime.utcnow())
        )
        
        if session:
            # 마지막 접근 시간 업데이트
            SessionService.update_last_accessed(session_token)
        
        return session
    
    @staticmethod
    def get_user_by_session(session_token: str) -> Optional[dict]:
        """
        세션으로 사용자 정보 조회
        
        Returns:
            user dict 또는 None
        """
        session = SessionService.get_session(session_token)
        if not session:
            return None
        
        user = db.fetchone(
            "SELECT * FROM users WHERE id = ? AND is_active = 1",
            (session['user_id'],)
        )
        
        return user
    
    @staticmethod
    def update_last_accessed(session_token: str):
        """마지막 접근 시간 업데이트"""
        db.execute(
            "UPDATE sessions SET last_accessed_at = ? WHERE session_token = ?",
            (datetime.utcnow(), session_token)
        )
    
    @staticmethod
    def delete_session(session_token: str):
        """세션 삭제 (로그아웃)"""
        db.execute(
            "DELETE FROM sessions WHERE session_token = ?",
            (session_token,)
        )
    
    @staticmethod
    def delete_user_sessions(user_id: int):
        """특정 사용자의 모든 세션 삭제 (강제 로그아웃)"""
        db.execute(
            "DELETE FROM sessions WHERE user_id = ?",
            (user_id,)
        )
    
    @staticmethod
    def cleanup_expired_sessions():
        """만료된 세션 정리 (주기적으로 실행)"""
        db.execute(
            "DELETE FROM sessions WHERE expires_at < ?",
            (datetime.utcnow(),)
        )

