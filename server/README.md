# Server - 운영 포털 백엔드

## 개요
AI 게임 대회 플랫폼의 백엔드 API 서버입니다. FastAPI 기반으로 구축되었으며, 사용자 인증, 제출 관리, 리더보드 등의 기능을 제공합니다.

## 주요 기능
- 사용자 인증 및 세션 관리 (스텁)
- 코드 제출 업로드 (`main.py` 또는 `main.cpp`)
- 제출 기록 조회
- 리더보드 조회
- 리플레이 다운로드
- Job Queue 관리 (engine과 연동용, 스텁)

## 기술 스택
- Python 3.11+
- FastAPI
- Pydantic (데이터 검증)
- TODO: 데이터베이스 (PostgreSQL/SQLite)

## 실행 방법

### 빠른 시작 (PostgreSQL 권장)

**1. PostgreSQL 설치 및 설정**

```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# macOS
brew install postgresql@15

# PostgreSQL 접속
sudo -u postgres psql

# DB 생성
CREATE DATABASE aicontest;
CREATE USER aicontest_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE aicontest TO aicontest_user;
\q
```

**2. 환경 설정**

```bash
# .env 파일 생성
cat > .env << 'EOF'
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:your_password@localhost:5432/aicontest
SESSION_SECRET_KEY=CHANGE_THIS_TO_RANDOM_KEY
SESSION_SECURE=false
EOF
```

**3. 의존성 설치**

```bash
pip install -r requirements.txt
```

**4. 서버 실행**

```bash
uvicorn app.main:app --reload --port 8000
```

스키마가 자동으로 생성됩니다!

**5. API 문서 확인**

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 개발용 빠른 시작 (SQLite)

PostgreSQL 설정이 어려우면 SQLite로 시작:

```bash
# .env 파일
DATABASE_TYPE=sqlite
DATABASE_URL=./data/database.db

# 실행
pip install -r requirements.txt
uvicorn app.main:app --reload
```

자세한 마이그레이션 가이드: [MIGRATION_GUIDE.md](./MIGRATION_GUIDE.md)

## API 엔드포인트

### Health Check
- `GET /health` - 서버 상태 확인

### 인증 (스텁)
- `POST /api/auth/login` - 로그인
- `POST /api/auth/logout` - 로그아웃
- `GET /api/auth/me` - 현재 사용자 정보

### 마이페이지 (스텁)
- `GET /api/me` - 내 정보 조회
- `PUT /api/me` - 내 정보 수정

### 제출 관리
- `POST /api/submissions` - 코드 제출 (파일 업로드)
- `GET /api/submissions` - 제출 기록 조회
- `POST /api/submissions/{id}/select-main` - 메인 제출 선택

### 리더보드
- `GET /api/leaderboard` - 순위 조회

### 리플레이
- `GET /api/replays/{game_id}` - 리플레이 다운로드/조회

### Job Queue (스텁)
- `GET /api/jobs` - 작업 목록
- `POST /api/jobs/{id}/claim` - 작업 할당

## 프로젝트 구조

```
server/
├─ app/
│   ├─ main.py           # FastAPI 엔트리포인트
│   ├─ settings.py       # 설정 관리
│   ├─ api/              # API 라우트
│   │   ├─ health.py
│   │   ├─ auth.py
│   │   ├─ me.py
│   │   ├─ submissions.py
│   │   ├─ jobs.py
│   │   ├─ results.py
│   │   └─ leaderboard.py
│   ├─ services/         # 비즈니스 로직
│   │   ├─ storage.py
│   │   └─ rate_limit.py
│   └─ schemas/          # Pydantic 스키마
│       └─ dto.py
├─ tests/                # 테스트
├─ data/                 # 런타임 데이터 (gitignore)
│   ├─ submissions/
│   └─ replays/
└─ requirements.txt
```

## 환경 변수

`.env` 파일 생성 (선택):

```
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
ALLOWED_ORIGINS=http://localhost:5173
MAX_FILE_SIZE=102400
DATA_DIR=./data
```

## 인증 시스템

✅ **세션 쿠키 기반 인증 구현 완료**

자세한 내용은 [README_AUTH.md](./README_AUTH.md) 참조

### 테스트 계정
- **관리자**: `admin` / `admin123`
- **일반 사용자**: `testuser` / `test123` (팀: TestTeam, 역할: LEADER)

### 주요 특징
- bcrypt 비밀번호 해싱
- HttpOnly 세션 쿠키 (XSS 방어)
- SameSite 설정 (CSRF 방어)
- CORS credentials 지원
- SQLite / PostgreSQL 지원

## 데이터베이스

✅ **SQLite 및 PostgreSQL 완벽 지원**

자세한 내용은 [README_DATABASE.md](./README_DATABASE.md) 참조

### SQLite (기본값 - 개발용)
```bash
# .env 또는 설정 없이 바로 실행 가능
DATABASE_TYPE=sqlite
DATABASE_URL=./data/database.db
```

### PostgreSQL (프로덕션 권장)
```bash
# .env
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://user:password@localhost:5432/aicontest
```

### 주요 특징
- **팀 중심 구조**: 제출은 팀에 귀속, 리더보드는 팀 단위
- **1 Job = 1 Game**: 명확한 작업 단위
- **BO3/BOx 지원**: Matches 테이블로 여러 게임 묶음
- **Job Queue**: Engine이 pull하는 방식
- **ENUM 타입**: PostgreSQL에서 타입 안정성
- **JSONB**: 유연한 params/stats 저장

## TODO
- [x] DB 스키마 설계 (✅ SQLite)
- [x] 세션 쿠키 인증 구현 (✅ 완료)
- [ ] Redis 기반 Job Queue 구현
- [ ] Engine 서버와 통신 연동
- [ ] Rate Limiting 실제 구현 (로그인 제한 등)
- [ ] 파일 저장소를 S3로 확장
- [ ] 테스트 코드 작성
- [ ] 로깅 및 모니터링
- [ ] PostgreSQL 마이그레이션 (프로덕션)

