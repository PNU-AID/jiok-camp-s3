"""
인증 미들웨어 및 의존성
"""
from fastapi import Request, HTTPException, status
from typing import Optional
from app.services.session import SessionService
from app.settings import settings


async def get_current_user(request: Request) -> Optional[dict]:
    """
    현재 로그인한 사용자 조회 (의존성)
    
    Usage:
        @app.get("/api/protected")
        async def protected(user = Depends(get_current_user)):
            if not user:
                raise HTTPException(401)
            return {"user": user}
    
    Returns:
        user dict 또는 None
    """
    # 쿠키에서 세션 토큰 가져오기
    session_token = request.cookies.get(settings.session_cookie_name)
    
    if not session_token:
        return None
    
    # 세션으로 사용자 조회
    user = SessionService.get_user_by_session(session_token)
    
    return user


async def require_auth(request: Request) -> dict:
    """
    인증 필수 의존성
    
    Usage:
        @app.get("/api/protected")
        async def protected(user = Depends(require_auth)):
            return {"user": user}
    
    Returns:
        user dict
    
    Raises:
        HTTPException(401) if not authenticated
    """
    user = await get_current_user(request)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    return user


async def require_admin(request: Request) -> dict:
    """
    관리자 권한 필수 의존성
    
    Returns:
        user dict
    
    Raises:
        HTTPException(403) if not admin
    """
    user = await require_auth(request)
    
    if not user.get('is_admin'):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return user

