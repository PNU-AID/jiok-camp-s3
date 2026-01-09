"""
마이페이지 API
"""
from fastapi import APIRouter, Depends
from app.schemas.dto import UserProfile, UserProfileUpdate
from app.middleware.auth import require_auth
from app.database.connection import db

router = APIRouter()


@router.get("/me", response_model=UserProfile)
async def get_my_profile(user: dict = Depends(require_auth)):
    """
    내 프로필 조회
    """
    # TODO: 실제 통계 계산 (제출 수, 최고 순위 등)
    return UserProfile(
        id=user['id'],
        username=user['username'],
        email=user['email'],
        display_name=user.get('display_name') or user['username'],
        total_submissions=0,  # TODO: 실제 조회
        best_rank=None,  # TODO: 실제 조회
        join_date=user['created_at']
    )


@router.put("/me", response_model=UserProfile)
async def update_my_profile(
    update: UserProfileUpdate,
    user: dict = Depends(require_auth)
):
    """
    내 프로필 수정
    """
    # DB 업데이트
    if update.email:
        db.execute(
            "UPDATE users SET email = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (update.email, user['id'])
        )
    
    if update.display_name:
        db.execute(
            "UPDATE users SET display_name = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (update.display_name, user['id'])
        )
    
    # 업데이트된 정보 조회
    updated_user = db.fetchone("SELECT * FROM users WHERE id = ?", (user['id'],))
    
    return UserProfile(
        id=updated_user['id'],
        username=updated_user['username'],
        email=updated_user['email'],
        display_name=updated_user.get('display_name') or updated_user['username'],
        total_submissions=0,  # TODO: 실제 조회
        best_rank=None,  # TODO: 실제 조회
        join_date=updated_user['created_at']
    )

