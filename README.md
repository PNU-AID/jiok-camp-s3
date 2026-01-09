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
- **포트**: 8001 (API), Worker는 백그라운드 프로세스
- **게임 규칙**: STDIO v1.2 프로토콜, Replay v1.0 JSONL 포맷

### 3. Frontend (프론트엔드)
- **기술 스택**: React, Vite, TypeScript
- **역할**: 사용자 인터페이스, 대시보드, 리플레이 뷰어
- **포트**: 5173 (기본값)

## 로컬 실행 방법 (MVP)

**주의**: MVP는 JSON 파일 기반으로 동작합니다. PostgreSQL 설정 불필요!

### 사전 요구사항
- Python 3.11+
- Node.js 18+

### 실행 순서

#### 1. Server 실행

```bash
cd server
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Server: http://127.0.0.1:8000
API Docs: http://127.0.0.1:8000/docs

#### 2. Engine API 실행 (별도 터미널)

```bash
cd engine
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8001
```

Engine: http://127.0.0.1:8001

#### 3. Engine Worker 실행 (별도 터미널)

```bash
cd engine
python -m app.worker.loop
```

Worker가 1초마다 server에서 job을 가져와 **실제 게임**을 실행합니다.
- AI 프로세스를 subprocess로 실행
- STDIO 프로토콜로 통신
- Replay JSONL 생성 및 업로드

#### 4. Frontend 실행 (별도 터미널)

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://127.0.0.1:5173

**로그인**: admin / admin

### MVP 사용 시나리오

1. 브라우저에서 http://127.0.0.1:5173 접속
2. admin/admin으로 로그인
3. `/submissions`에서 main.py 또는 main.cpp 업로드
4. Engine worker가 자동으로 job 처리 (콘솔 확인)
   - 제출 코드 vs 샘플 AI (random_walk.py) 대결
   - 실제 게임 진행 (맵 생성, STDIO 통신, 턴 처리)
   - Replay JSONL 생성
5. `/dashboard`에서 게임 결과 확인
6. "리플레이 보기"를 클릭하여 replay.jsonl 확인
   - START: 맵, 시작 위치
   - BET: 우선권 베팅 결과
   - TURN: 각 턴의 행동, 결과, VIEW 패치
   - END: 승자, 이유, 턴 수

자세한 내용: [server/README.md](server/README.md) | [engine/README.md](engine/README.md) | [frontend/README.md](frontend/README.md)

### 로컬 게임 테스트 (Engine 단독)

샘플 AI끼리 대결시켜서 엔진 동작 확인:

```bash
cd engine
python test_local_game.py
```

또는 직접 AI 파일 지정:

```bash
python -m app.game.engine_core app/sample_ai/goal_seeker.py app/sample_ai/random_walk.py
```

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
