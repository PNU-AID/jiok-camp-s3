# 인증 시스템 가이드

## 세션 쿠키 기반 인증

### 개요
이 프로젝트는 세션 쿠키 기반 인증을 사용합니다. JWT 대신 세션 쿠키를 사용하는 이유:
- 보안: HttpOnly 쿠키로 XSS 공격 방어
- 간편함: 클라이언트에서 토큰 관리 불필요
- 서버 제어: 세션 강제 만료/로그아웃 가능

### 로그인 플로우

1. **로그인 요청**
   ```
   POST /api/auth/login
   Content-Type: application/json
   
   {
     "username": "testuser",
     "password": "test123"
   }
   ```

2. **서버 처리**
   - username/password 검증 (bcrypt)
   - sessions 테이블에 새 세션 생성
   - 세션 토큰 생성 (secure random)
   - HttpOnly 쿠키로 세션 토큰 발급

3. **응답**
   ```
   Set-Cookie: ai_contest_session=<token>; HttpOnly; Secure; SameSite=Lax; Max-Age=604800
   
   {
     "success": true,
     "token": "<token>",  // 클라이언트는 사용 안 함
     "user": {
       "id": 1,
       "username": "testuser",
       "email": "test@example.com"
     }
   }
   ```

### 인증된 요청

클라이언트는 모든 API 요청 시 `credentials: "include"` 설정:

```typescript
// frontend/src/api/client.ts
fetch(url, {
  credentials: 'include',  // 쿠키 자동 전송
  headers: { ... }
})
```

서버는 쿠키의 세션 토큰으로 사용자 인증:

```python
# server/app/middleware/auth.py
@router.get("/api/protected")
async def protected(user = Depends(require_auth)):
    return {"user": user}
```

### 로그아웃

```
POST /api/auth/logout
```

- 세션 삭제 (DB에서 제거)
- 쿠키 만료

### 보안 설정

#### 쿠키 옵션 (필수)

```python
response.set_cookie(
    key="ai_contest_session",
    value=session_token,
    max_age=604800,          # 7일
    httponly=True,           # JS로 접근 불가 (XSS 방어)
    secure=True,             # HTTPS에서만 전송 (프로덕션)
    samesite="lax",          # CSRF 방어
    path="/"
)
```

- **HttpOnly**: JavaScript로 쿠키 읽기 불가 → XSS 공격 방어
- **Secure**: HTTPS에서만 전송 (개발 환경에서는 `False`)
- **SameSite**: Cross-site 요청 제한 (`lax` 또는 `strict`)

#### 비밀번호 해싱

```python
# bcrypt 사용 (강력한 해싱)
password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
```

#### CORS 설정 (중요)

세션 쿠키를 사용하려면:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 정확한 origin (와일드카드 불가)
    allow_credentials=True,                   # 쿠키 전송 허용
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**주의**: `allow_credentials=True`일 때 `allow_origins=["*"]`는 불가능!

### DB 스키마

#### users 테이블
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,  -- bcrypt
    email VARCHAR(255) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

#### sessions 테이블
```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP,
    last_accessed_at TIMESTAMP,
    ip_address VARCHAR(50),
    user_agent TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### 테스트 계정

스키마 초기화 시 자동 생성:

- **관리자**
  - username: `admin`
  - password: `admin123`
  - email: `admin@example.com`

- **일반 사용자**
  - username: `testuser`
  - password: `test123`
  - email: `test@example.com`

### 세션 관리

#### 세션 생성
```python
from app.services.session import SessionService

session_token = SessionService.create_session(
    user_id=user['id'],
    ip_address=request.client.host,
    user_agent=request.headers.get("user-agent")
)
```

#### 세션 검증
```python
user = SessionService.get_user_by_session(session_token)
if user:
    # 인증 성공
    pass
```

#### 세션 삭제
```python
# 단일 세션 삭제 (로그아웃)
SessionService.delete_session(session_token)

# 사용자의 모든 세션 삭제 (강제 로그아웃)
SessionService.delete_user_sessions(user_id)
```

#### 만료된 세션 정리
```python
# 주기적으로 실행 (cron job)
SessionService.cleanup_expired_sessions()
```

### 미들웨어 사용

#### 선택적 인증
```python
from fastapi import Depends
from app.middleware.auth import get_current_user

@router.get("/api/optional")
async def optional(user = Depends(get_current_user)):
    if user:
        return {"message": f"Hello, {user['username']}"}
    return {"message": "Hello, guest"}
```

#### 필수 인증
```python
from app.middleware.auth import require_auth

@router.get("/api/protected")
async def protected(user = Depends(require_auth)):
    return {"user": user}  # user는 항상 존재
```

#### 관리자 권한
```python
from app.middleware.auth import require_admin

@router.get("/api/admin")
async def admin_only(user = Depends(require_admin)):
    return {"admin": user}
```

### 프로덕션 체크리스트

- [ ] `session_secure=True` (HTTPS 필수)
- [ ] `session_secret_key` 변경 (환경 변수)
- [ ] HTTPS 인증서 설정
- [ ] Rate Limiting 활성화
- [ ] 세션 만료 시간 조정
- [ ] 로그인 시도 횟수 제한
- [ ] 의심스러운 활동 로깅
- [ ] DB 백업 설정

### 문제 해결

#### 쿠키가 전송되지 않음
- CORS `allow_credentials=True` 확인
- Frontend `credentials: 'include'` 확인
- Origin 정확히 일치하는지 확인 (포트 포함)

#### 401 에러
- 세션이 만료되었는지 확인
- 로그인 후 쿠키가 설정되었는지 확인 (브라우저 개발자 도구)

#### CORS 에러
- `allowed_origins`에 정확한 프론트엔드 URL 등록
- 와일드카드(`*`) 사용 불가 (`credentials=True`일 때)

### 향후 개선 사항

- [ ] Redis로 세션 저장 (성능 향상)
- [ ] 2FA (이중 인증)
- [ ] OAuth 소셜 로그인
- [ ] 비밀번호 찾기/재설정
- [ ] 이메일 인증
- [ ] IP 화이트리스트
- [ ] 디바이스 관리 (세션 목록 보기)

