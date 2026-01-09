"""
Authentication API (스텁)
TODO: 실제 JWT 인증 구현
"""
from fastapi import APIRouter, HTTPException
from app.schemas.dto import LoginRequest, LoginResponse, UserInfo

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """
    로그인 (스텁)
    TODO: 실제 DB 조회 및 JWT 토큰 발급
    """
    # 스텁: 모든 로그인 허용
    if not request.username or not request.password:
        raise HTTPException(status_code=400, detail="Username and password required")
    
    return LoginResponse(
        success=True,
        token="dummy-jwt-token-" + request.username,
        user=UserInfo(
            id=1,
            username=request.username,
            email=f"{request.username}@example.com"
        )
    )


@router.post("/logout")
async def logout():
    """
    로그아웃 (스텁)
    TODO: 세션 무효화
    """
    return {"success": True, "message": "Logged out"}


@router.get("/me", response_model=UserInfo)
async def get_current_user():
    """
    현재 사용자 정보 조회 (스텁)
    TODO: JWT 토큰 검증 및 사용자 정보 반환
    """
    return UserInfo(
        id=1,
        username="user1",
        email="user1@example.com"
    )

