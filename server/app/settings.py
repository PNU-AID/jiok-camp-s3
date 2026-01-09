"""
Application settings
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Server
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    
    # CORS
    allowed_origins: List[str] = [
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",
    ]
    
    # Session
    session_secret_key: str = "your-secret-key-change-this-in-production"
    session_cookie_name: str = "ai_contest_session"
    session_max_age: int = 7 * 24 * 60 * 60  # 7일 (초 단위)
    session_secure: bool = False  # 개발 환경에서는 False, 프로덕션에서는 True
    session_samesite: str = "lax"  # "lax" or "strict"
    
    # Database
    database_type: str = "postgresql"  # "postgresql" (권장) or "sqlite" (개발용)
    database_url: str = "postgresql://aicontest_user:password@localhost:5432/aicontest"
    # SQLite (개발용): "./data/database.db"
    # PostgreSQL (프로덕션): "postgresql://user:password@localhost:5432/aicontest"
    
    # File upload
    max_file_size: int = 102400  # 100KB
    allowed_extensions: List[str] = [".py", ".cpp"]
    
    # Data directories
    data_dir: str = "./data"
    submissions_dir: str = "./data/submissions"
    replays_dir: str = "./data/replays"
    
    # Rate limiting
    max_submissions_per_day: int = 50
    max_login_attempts: int = 5
    
    class Config:
        env_file = ".env"


settings = Settings()

