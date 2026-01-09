"""
마이페이지 API (스텁)
"""
from fastapi import APIRouter
from app.schemas.dto import UserProfile, UserProfileUpdate

router = APIRouter()


@router.get("/me", response_model=UserProfile)
async def get_my_profile():
    """
    내 프로필 조회 (스텁)
    TODO: 실제 DB에서 사용자 정보 조회
    """
    return UserProfile(
        id=1,
        username="user1",
        email="user1@example.com",
        display_name="User One",
        total_submissions=5,
        best_rank=3,
        join_date="2026-01-01T00:00:00Z"
    )


@router.put("/me", response_model=UserProfile)
async def update_my_profile(update: UserProfileUpdate):
    """
    내 프로필 수정 (스텁)
    TODO: 실제 DB 업데이트
    """
    return UserProfile(
        id=1,
        username="user1",
        email=update.email or "user1@example.com",
        display_name=update.display_name or "User One",
        total_submissions=5,
        best_rank=3,
        join_date="2026-01-01T00:00:00Z"
    )

