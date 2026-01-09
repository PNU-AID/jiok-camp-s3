# AI Game Contest Platform

AI 게임 대회를 위한 통합 플랫폼입니다. 참가자가 코드를 제출하고, 자동으로 시뮬레이션/채점이 이루어지며, 리플레이를 확인할 수 있습니다.

## 프로젝트 구조

```
ai-game-contest/
├─ shared/           # 공용 스펙/상수 (단일 진실)
├─ docs/             # 노션용 문서 백업
├─ infra/            # 로컬/배포용 도구
├─ server/           # 운영 포털 백엔드 (FastAPI, API-only)
├─ engine/           # 시뮬레이션/채점 서버 (FastAPI)
└─ frontend/         # 프론트엔드 (React + Vite + TypeScript)
```

## 구성 요소

### 1. Server (운영 포털 백엔드)
- **기술 스택**: FastAPI, Python 3.11+
- **역할**: 사용자 인증, 제출 관리, 리더보드, API 제공
- **포트**: 8000 (기본값)

### 2. Engine (시뮬레이션/채점 서버)
- **기술 스택**: FastAPI, Python 3.11+
- **역할**: 제출 코드 빌드/실행, 게임 시뮬레이션, 리플레이 생성
- **포트**: 8001 (기본값)

### 3. Frontend (프론트엔드)
- **기술 스택**: React, Vite, TypeScript
- **역할**: 사용자 인터페이스, 대시보드, 리플레이 뷰어
- **포트**: 5173 (기본값)

## 로컬 실행 방법

### 사전 요구사항
- Python 3.11+
- Node.js 18+
- (선택) Docker & Docker Compose

### 1. Server 실행 (PostgreSQL)

```bash
# 1. PostgreSQL 설치 및 DB 생성 (한 번만)
sudo -u postgres psql
CREATE DATABASE aicontest;
CREATE USER aicontest_user WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE aicontest TO aicontest_user;
\q

# 2. 환경 설정
cd server
cat > .env << 'EOF'
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:password@localhost:5432/aicontest
SESSION_SECRET_KEY=$(openssl rand -hex 32)
EOF

# 3. 실행
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

자세한 내용: [server/README.md](server/README.md) | [server/MIGRATION_GUIDE.md](server/MIGRATION_GUIDE.md)

### 2. Engine 실행

```bash
cd engine
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

자세한 내용: [engine/README.md](engine/README.md)

### 3. Frontend 실행

```bash
cd frontend
npm install
npm run dev
```

자세한 내용: [frontend/README.md](frontend/README.md)

### Docker Compose로 전체 실행 (TODO)

```bash
cd infra
docker-compose up
```

## 개발 가이드

### Shared 스펙
- `shared/constants/`: 액션, 결과, 우선순위 상수
- `shared/protocol/`: STDIO v1.2 프로토콜 문서
- `shared/replay_schema/`: 리플레이 스키마 문서

모든 컴포넌트는 `shared/` 폴더의 스펙을 단일 진실 원천(Single Source of Truth)으로 사용합니다.

### 문서
- `docs/`: 게임 규칙, 토너먼트 규칙, 코드 규칙, 프로토콜 등

## TODO

### ✅ 완료
- [x] DB 스키마 설계 (SQLite + PostgreSQL)
  - 팀 중심 구조
  - 1 Job = 1 Game 명확화
  - BO3/BOx Matches 지원
  - ENUM 타입 (PostgreSQL)
  - Job Queue 설계
- [x] 세션 쿠키 인증 구현 (bcrypt, HttpOnly)

### 🚧 진행 중
- [ ] Job Queue 구현 (Redis + Celery 또는 RabbitMQ)
- [ ] Server ↔ Engine 간 작업 연동
- [ ] 실제 게임 프로토콜 구현 (STDIO v1.2)
- [ ] 리플레이 뷰어 완성

### 📋 계획
- [ ] Rate Limiting 실제 구현
- [ ] Docker 이미지 빌드 및 배포 설정
- [ ] CI/CD 파이프라인 구성
- [ ] PostgreSQL 마이그레이션 (프로덕션)
- [ ] 보안 강화 (input validation, 샌드박스 등)
- [ ] 모니터링 및 로깅

## 라이선스
TODO
