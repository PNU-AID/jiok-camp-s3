"""
Engine settings
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Engine settings"""
    
    # Server
    server_host: str = "0.0.0.0"
    server_port: int = 8001
    
    # Execution
    python_cmd: str = "python3"
    cpp_compiler: str = "g++"
    cpp_flags: str = "-O2 -std=c++20"
    
    # Timeouts
    compile_timeout: int = 30  # seconds
    turn_timeout: float = 1.0  # seconds
    game_timeout: int = 300  # seconds (5 minutes)
    
    # Limits
    max_memory: int = 512 * 1024 * 1024  # 512MB
    max_turns: int = 100
    
    # Directories
    data_dir: str = "./data"
    workdir: str = "./data/workdir"
    replay_dir: str = "./data/replays"
    
    # Game settings
    map_width: int = 10
    map_height: int = 10
    initial_hp: int = 100
    
    class Config:
        env_file = ".env"


settings = Settings()

