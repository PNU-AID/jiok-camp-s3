"""
인증 서비스
비밀번호 해싱 및 검증
"""
import bcrypt
from typing import Optional
from app.database.connection import db


class AuthService:
    """인증 관련 서비스"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        비밀번호 해싱 (bcrypt)
        
        Args:
            password: 평문 비밀번호
        
        Returns:
            해시된 비밀번호
        """
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """
        비밀번호 검증
        
        Args:
            password: 평문 비밀번호
            password_hash: 저장된 해시
        
        Returns:
            일치 여부
        """
        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                password_hash.encode('utf-8')
            )
        except Exception:
            return False
    
    @staticmethod
    def authenticate_user(username: str, password: str) -> Optional[dict]:
        """
        사용자 인증
        
        Args:
            username: 사용자명
            password: 비밀번호
        
        Returns:
            user dict 또는 None
        """
        user = db.fetchone(
            "SELECT * FROM users WHERE username = ? AND is_active = 1",
            (username,)
        )
        
        if not user:
            return None
        
        if not AuthService.verify_password(password, user['password_hash']):
            return None
        
        return user
    
    @staticmethod
    def create_user(username: str, password: str, email: str, display_name: str = None) -> int:
        """
        사용자 생성
        
        Returns:
            user_id
        """
        password_hash = AuthService.hash_password(password)
        
        user_id = db.execute(
            """
            INSERT INTO users (username, password_hash, email, display_name)
            VALUES (?, ?, ?, ?)
            """,
            (username, password_hash, email, display_name or username)
        )
        
        return user_id
    
    @staticmethod
    def update_password(user_id: int, new_password: str):
        """비밀번호 변경"""
        password_hash = AuthService.hash_password(new_password)
        
        db.execute(
            "UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?",
            (password_hash, datetime.utcnow(), user_id)
        )


# 필요한 import 추가
from datetime import datetime

