"""
Data Transfer Objects (DTO)
Pydantic 스키마 정의
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List


# Auth
class LoginRequest(BaseModel):
    username: str
    password: str


class UserInfo(BaseModel):
    id: int
    username: str
    email: str


class LoginResponse(BaseModel):
    success: bool
    token: str
    user: UserInfo


# User Profile
class UserProfile(BaseModel):
    id: int
    username: str
    email: str
    display_name: str
    total_submissions: int
    best_rank: Optional[int] = None
    join_date: str


class UserProfileUpdate(BaseModel):
    email: Optional[EmailStr] = None
    display_name: Optional[str] = None


# Submissions
class SubmissionResponse(BaseModel):
    id: str
    filename: str
    size: int
    status: str
    created_at: str
    message: str


class SubmissionListItem(BaseModel):
    id: str
    filename: str
    status: str  # uploaded, processing, completed, failed
    language: str  # python, cpp
    created_at: str
    is_main: bool
    score: Optional[float] = None
    rank: Optional[int] = None
    error: Optional[str] = None


# Jobs
class JobInfo(BaseModel):
    id: str
    type: str  # match, evaluation
    status: str  # pending, running, completed, failed
    submission_ids: List[str]
    created_at: str
    completed_at: Optional[str] = None


# Leaderboard
class LeaderboardEntry(BaseModel):
    rank: int
    username: str
    display_name: str
    score: float
    wins: int
    losses: int
    draws: int
    total_games: int
    submission_id: str
    language: str
    last_updated: str

