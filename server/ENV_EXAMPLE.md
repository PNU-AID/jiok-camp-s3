# 환경 변수 설정 예제

`.env` 파일을 생성하여 아래 내용을 참고하세요.

## 개발 환경 (SQLite)

```bash
# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# CORS (프론트엔드 주소)
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000

# Session
SESSION_SECRET_KEY=your-secret-key-change-this-in-production
SESSION_COOKIE_NAME=ai_contest_session
SESSION_MAX_AGE=604800  # 7일 (초)
SESSION_SECURE=false  # 개발 환경
SESSION_SAMESITE=lax

# Database - SQLite (기본값)
DATABASE_TYPE=sqlite
DATABASE_URL=./data/database.db

# File Upload
MAX_FILE_SIZE=102400  # 100KB
ALLOWED_EXTENSIONS=.py,.cpp

# Data Directories
DATA_DIR=./data
SUBMISSIONS_DIR=./data/submissions
REPLAYS_DIR=./data/replays

# Rate Limiting
MAX_SUBMISSIONS_PER_DAY=50
MAX_LOGIN_ATTEMPTS=5
```

## 프로덕션 환경 (PostgreSQL)

```bash
# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# CORS (실제 프론트엔드 도메인)
ALLOWED_ORIGINS=https://your-domain.com

# Session
SESSION_SECRET_KEY=$(openssl rand -hex 32)  # 강력한 랜덤 키 생성
SESSION_COOKIE_NAME=ai_contest_session
SESSION_MAX_AGE=604800
SESSION_SECURE=true  # HTTPS 필수
SESSION_SAMESITE=strict  # 더 강력한 보안

# Database - PostgreSQL
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:strong_password@localhost:5432/aicontest

# File Upload
MAX_FILE_SIZE=102400
ALLOWED_EXTENSIONS=.py,.cpp

# Data Directories
DATA_DIR=/var/app/data
SUBMISSIONS_DIR=/var/app/data/submissions
REPLAYS_DIR=/var/app/data/replays

# Rate Limiting
MAX_SUBMISSIONS_PER_DAY=50
MAX_LOGIN_ATTEMPTS=5
```

## 주요 설정 설명

### SESSION_SECRET_KEY
- 세션 토큰 생성에 사용되는 비밀 키
- **절대 공개 저장소에 커밋하지 마세요!**
- 프로덕션에서는 강력한 랜덤 키 생성:
  ```bash
  openssl rand -hex 32
  ```

### SESSION_SECURE
- `true`: HTTPS에서만 쿠키 전송 (프로덕션 필수)
- `false`: HTTP에서도 쿠키 전송 (개발 환경만)

### DATABASE_URL
- SQLite: `./data/database.db` (파일 경로)
- PostgreSQL: `postgresql://user:password@host:port/dbname`

## PostgreSQL 설정

### 1. 데이터베이스 생성

```bash
sudo -u postgres psql

CREATE DATABASE aicontest;
CREATE USER aicontest_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE aicontest TO aicontest_user;
\q
```

### 2. 연결 테스트

```bash
psql -U aicontest_user -d aicontest -h localhost
```

### 3. `.env` 파일 생성

```bash
cat > .env << EOF
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:your_password@localhost:5432/aicontest
SESSION_SECRET_KEY=$(openssl rand -hex 32)
SESSION_SECURE=true
EOF
```

## 보안 체크리스트

- [ ] `SESSION_SECRET_KEY` 변경 (랜덤 생성)
- [ ] `SESSION_SECURE=true` (프로덕션)
- [ ] PostgreSQL 비밀번호 강력하게 설정
- [ ] `.env` 파일 절대 커밋하지 않기 (`.gitignore`에 포함됨)
- [ ] ALLOWED_ORIGINS 정확히 설정 (와일드카드 사용 금지)
- [ ] HTTPS 인증서 설정 (Let's Encrypt)

