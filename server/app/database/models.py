"""
Database models (Pydantic)
실제 ORM은 추후 SQLAlchemy로 전환 가능
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr


class User(BaseModel):
    id: int
    username: str
    email: str
    display_name: Optional[str] = None
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime


class Session(BaseModel):
    id: int
    session_token: str
    user_id: int
    expires_at: datetime
    created_at: datetime
    last_accessed_at: datetime
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class Submission(BaseModel):
    id: int
    user_id: int
    filename: str
    language: str
    file_path: str
    file_size: int
    status: str
    is_main: bool
    build_log: Optional[str] = None
    created_at: datetime


class Game(BaseModel):
    id: int
    game_id: str
    player1_submission_id: int
    player2_submission_id: int
    winner: Optional[int] = None
    result: Optional[str] = None
    player1_hp: Optional[int] = None
    player2_hp: Optional[int] = None
    total_turns: Optional[int] = None
    replay_path: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime


class Match(BaseModel):
    id: int
    match_type: str
    player1_submission_id: int
    player2_submission_id: int
    player1_wins: int = 0
    player2_wins: int = 0
    winner: Optional[int] = None
    status: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime


class LeaderboardEntry(BaseModel):
    user_id: int
    submission_id: int
    score: float
    wins: int
    losses: int
    draws: int
    total_games: int
    rank: Optional[int] = None
    last_updated: datetime

