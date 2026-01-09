"""
Authentication API (세션 쿠키 기반)
"""
from fastapi import APIRouter, HTTPException, Response, Request, Depends, status
from app.schemas.dto import LoginRequest, LoginResponse, UserInfo
from app.services.auth import AuthService
from app.services.session import SessionService
from app.middleware.auth import get_current_user, require_auth
from app.settings import settings

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, response: Response, http_request: Request):
    """
    로그인 (세션 쿠키 발급)
    
    - username/password 검증
    - 세션 생성 및 쿠키 설정
    """
    # 사용자 인증
    user = AuthService.authenticate_user(request.username, request.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # 세션 생성
    ip_address = http_request.client.host if http_request.client else None
    user_agent = http_request.headers.get("user-agent")
    
    session_token = SessionService.create_session(
        user_id=user['id'],
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    # 세션 쿠키 설정
    response.set_cookie(
        key=settings.session_cookie_name,
        value=session_token,
        max_age=settings.session_max_age,
        httponly=True,  # JS로 접근 불가 (XSS 방어)
        secure=settings.session_secure,  # HTTPS에서만 전송 (프로덕션)
        samesite=settings.session_samesite,  # CSRF 방어
        path="/"
    )
    
    return LoginResponse(
        success=True,
        token=session_token,  # 프론트엔드는 사용 안 함 (쿠키 사용)
        user=UserInfo(
            id=user['id'],
            username=user['username'],
            email=user['email']
        )
    )


@router.post("/logout")
async def logout(response: Response, request: Request):
    """
    로그아웃
    
    - 세션 삭제
    - 쿠키 만료
    """
    session_token = request.cookies.get(settings.session_cookie_name)
    
    if session_token:
        SessionService.delete_session(session_token)
    
    # 쿠키 삭제
    response.delete_cookie(
        key=settings.session_cookie_name,
        path="/"
    )
    
    return {"success": True, "message": "Logged out"}


@router.get("/me", response_model=UserInfo)
async def get_me(user: dict = Depends(get_current_user)):
    """
    현재 사용자 정보 조회
    
    - 세션 쿠키로 인증
    """
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    return UserInfo(
        id=user['id'],
        username=user['username'],
        email=user['email']
    )


@router.post("/register", response_model=UserInfo)
async def register(request: LoginRequest):
    """
    회원가입 (선택적)
    
    TODO: 이메일 검증, 중복 확인 등
    """
    try:
        user_id = AuthService.create_user(
            username=request.username,
            password=request.password,
            email=f"{request.username}@example.com"  # TODO: 실제 이메일 입력
        )
        
        return UserInfo(
            id=user_id,
            username=request.username,
            email=f"{request.username}@example.com"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration failed: {str(e)}"
        )

