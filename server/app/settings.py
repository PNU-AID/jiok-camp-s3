"""
Server settings (MVP - 간단한 설정)
"""
import os

class Settings:
    """Server settings"""
    
    # Server
    server_host: str = "127.0.0.1"
    server_port: int = 8000
    
    # CORS
    allowed_origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]
    
    # Session
    session_secret_key: str = "mvp-secret-key"
    session_cookie_name: str = "sid"
    session_max_age: int = 86400
    session_secure: bool = False
    session_samesite: str = "lax"
    
    # Database (MVP - JSON 파일)
    database_type: str = "json"
    database_url: str = "./data/_db"
    
    # File upload
    max_file_size: int = 102400
    allowed_extensions = [".py", ".cpp"]
    
    # Data directories
    data_dir: str = "./data"
    submissions_dir: str = "./data/submissions"
    replays_dir: str = "./data/replays"
    
    # Rate limiting
    max_submissions_per_day: int = 50
    max_login_attempts: int = 5

settings = Settings()
