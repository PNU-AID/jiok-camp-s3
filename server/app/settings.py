"""
Application settings
"""
from pydantic_settings import BaseSettings
from typing import List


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
    
    # File upload
    max_file_size: int = 102400  # 100KB
    allowed_extensions: List[str] = [".py", ".cpp"]
    
    # Data directories
    data_dir: str = "./data"
    submissions_dir: str = "./data/submissions"
    replays_dir: str = "./data/replays"
    
    # Rate limiting (TODO: implement with Redis)
    max_submissions_per_day: int = 50
    
    class Config:
        env_file = ".env"


settings = Settings()

