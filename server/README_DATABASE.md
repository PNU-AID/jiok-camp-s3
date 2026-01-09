# 데이터베이스 스키마 가이드

## 개요

이 프로젝트는 SQLite와 PostgreSQL을 모두 지원합니다.

- **개발 환경**: SQLite (설정 불필요, 파일 기반)
- **프로덕션 환경**: PostgreSQL (권장)

## 데이터베이스 선택

### SQLite (기본값)

```python
# server/app/settings.py 또는 .env
DATABASE_TYPE=sqlite
DATABASE_URL=./data/database.db
```

**장점:**
- 설정 불필요
- 빠른 시작
- 로컬 개발에 적합

**단점:**
- 동시성 제한
- 대규모 트래픽 처리 어려움

### PostgreSQL (프로덕션 권장)

```python
# .env
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://user:password@localhost:5432/aicontest
```

**장점:**
- 높은 동시성
- ENUM 타입 지원
- JSONB 성능 우수
- 트랜잭션 안정성

**단점:**
- 별도 설치/설정 필요

## PostgreSQL 설정

### 1. PostgreSQL 설치

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# macOS (Homebrew)
brew install postgresql@15
brew services start postgresql@15

# Windows
# PostgreSQL 공식 웹사이트에서 설치 프로그램 다운로드
```

### 2. 데이터베이스 생성

```bash
# PostgreSQL 사용자로 전환
sudo -u postgres psql

# 데이터베이스 생성
CREATE DATABASE aicontest;
CREATE USER aicontest_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE aicontest TO aicontest_user;
\q
```

### 3. 환경 변수 설정

```bash
# .env 파일 생성
cat > server/.env << EOF
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:your_password@localhost:5432/aicontest
SESSION_SECRET_KEY=$(openssl rand -hex 32)
SESSION_SECURE=true
EOF
```

### 4. 서버 실행

```bash
cd server
pip install -r requirements.txt  # psycopg2-binary 포함
uvicorn app.main:app --reload
```

스키마가 자동으로 생성됩니다.

## 스키마 구조

### 핵심 엔티티

#### 1. **Teams** (팀)
- `id`: 팀 고유 ID
- `name`: 팀 이름 (고유)
- `active_submission_id`: 현재 활성화된 제출 (리더보드용)
- `created_at`: 생성 시각

#### 2. **Users** (사용자)
- `id`: 사용자 고유 ID
- `username`: 사용자명 (고유)
- `password_hash`: bcrypt 해시
- `role`: ADMIN 또는 MEMBER
- `team_id`: 소속 팀 (NULL 가능)
- `is_active`: 활성화 여부
- `created_at`, `updated_at`, `last_login_at`

#### 3. **Sessions** (세션)
- `id`: 세션 ID
- `user_id`: 사용자 FK
- `session_token`: 랜덤 토큰 (고유)
- `expires_at`: 만료 시각
- `revoked_at`: 강제 로그아웃 시각
- `ip_addr`, `user_agent`: 추적용

#### 4. **Team Members** (팀 멤버십)
- `team_id`, `user_id`: 복합 PK
- `team_role`: LEADER 또는 MEMBER
- `joined_at`: 가입 시각

#### 5. **Submissions** (제출)
- `id`: 제출 ID
- `team_id`: 팀 FK
- `user_id`: 제출한 사용자 FK
- `language`: PYTHON 또는 CPP
- `filename`: main.py 또는 main.cpp
- `file_path`: 저장 경로
- `file_sha256`: 파일 해시 (중복 방지)
- `status`: UPLOADED, QUEUED, BUILT, FAILED, EVALUATED
- `message`, `build_log_path`: 로그
- `created_at`

#### 6. **Jobs** (작업 큐)
- **1 job == 1 game** (중요!)
- `id`: 작업 ID
- `job_type`: EVAL_BASELINE, HEAD_TO_HEAD, TOURNAMENT_GAME
- `status`: PENDING, RUNNING, DONE, FAILED, CANCELED
- `priority`: 우선순위 (높을수록 먼저)
- `submission_a_id`, `submission_b_id`: 대결 제출
- `baseline_version`: 베이스라인 버전 (submission_b가 NULL일 때)
- `seed`: 난수 시드
- `params`: JSONB (맵 크기, 시야, 룰 버전 등)
- `lease_owner`, `lease_until`: 작업 잠금 (Engine worker)
- `attempt`: 재시도 횟수
- `error_reason`, `engine_log_path`
- `created_at`, `started_at`, `finished_at`

#### 7. **Games** (게임 결과)
- `id`: 게임 ID
- `job_id`: 작업 FK (1:1 관계)
- `submission_a_id`, `submission_b_id`: 참가 제출
- `seed`: 난수 시드
- `turns`: 총 턴 수
- `result`: A_WIN, B_WIN, DRAW, ERROR
- `end_reason`: GOAL, TIMEOUT, INVALID_IO, CRASH, INTERNAL_ERROR
- `stats`: JSONB (추가 통계)
- `created_at`

#### 8. **Replays** (리플레이)
- `id`: 리플레이 ID
- `game_id`: 게임 FK (1:1 관계)
- `format`: JSONL_V1
- `path`: replay.jsonl 파일 경로
- `size_bytes`, `sha256`: 파일 정보
- `created_at`

#### 9. **Matches** (매치 - BO3/BOx)
- `id`: 매치 ID
- `team_a_id`, `team_b_id`: 참가 팀
- `status`: PENDING, RUNNING, DONE, CANCELED
- `best_of`: 3 (BO3), 5 (BO5), 등
- `rule_set`: 룰셋 버전
- `params`: JSONB (매치 레벨 설정)
- `winner_team_id`: 승리 팀
- `created_by_user_id`: 생성자 (관리자)
- `created_at`, `started_at`, `finished_at`

#### 10. **Match Games** (매치-게임 연결)
- `id`: 연결 ID
- `match_id`: 매치 FK
- `game_id`: 게임 FK
- `game_no`: 게임 순서 (1, 2, 3, ...)
- `created_at`

#### 11. **Rate Limit Events** (제출 제한)
- `id`: 이벤트 ID
- `team_id`: 팀 FK
- `user_id`: 사용자 FK (NULL 가능)
- `event_type`: SUBMIT, 등
- `created_at`

### 주요 설계 포인트

#### 1. 팀 중심 구조
- 제출은 개인이 하지만 **팀에 귀속**
- 리더보드는 **팀 단위**
- `teams.active_submission_id`: 현재 활성화된 제출

#### 2. 1 Job = 1 Game
- Job은 단일 게임 실행
- BO3는 Match로 표현하고, 3개의 Job/Game 생성

#### 3. Session 기반 인증
- JWT 대신 세션 토큰 사용
- 서버가 세션 제어 가능 (강제 로그아웃)

#### 4. Job Queue 설계
- `status`: PENDING → Engine이 pick → RUNNING → DONE/FAILED
- `lease_owner`, `lease_until`: 작업 잠금 (타임아웃 시 재할당)
- `priority`: 토너먼트 > HEAD_TO_HEAD > EVAL_BASELINE

#### 5. ENUM 타입 (PostgreSQL)
- 타입 안정성
- 성능 최적화
- 명확한 값 제한

## 마이그레이션

### SQLite → PostgreSQL

1. **데이터 내보내기**

```bash
# SQLite에서 덤프
sqlite3 data/database.db .dump > dump.sql
```

2. **변환 및 가져오기**

```bash
# SQLite → PostgreSQL 변환 (수동 또는 도구 사용)
# 주의: AUTOINCREMENT, 타입 등 변환 필요

# PostgreSQL로 가져오기
psql -U aicontest_user -d aicontest -f converted_dump.sql
```

3. **설정 변경**

```bash
# .env
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:password@localhost:5432/aicontest
```

## 인덱스 전략

### 자주 사용되는 쿼리

```sql
-- 1. 세션 조회 (로그인)
SELECT * FROM sessions WHERE session_token = ? AND expires_at > now();
-- Index: idx_sessions_token (UNIQUE)

-- 2. Job 가져오기 (Engine)
SELECT * FROM jobs 
WHERE status = 'PENDING' 
ORDER BY priority DESC, created_at ASC 
LIMIT 1;
-- Index: idx_jobs_pickup (status, priority, created_at)

-- 3. 팀 제출 목록
SELECT * FROM submissions 
WHERE team_id = ? 
ORDER BY created_at DESC;
-- Index: idx_submissions_team_created

-- 4. 게임 결과 조회
SELECT * FROM games 
WHERE submission_a_id = ? OR submission_b_id = ?
ORDER BY created_at DESC;
-- Index: idx_games_sub_a_created, idx_games_sub_b_created
```

## 백업

### PostgreSQL 백업

```bash
# 전체 백업
pg_dump -U aicontest_user aicontest > backup_$(date +%Y%m%d).sql

# 압축 백업
pg_dump -U aicontest_user aicontest | gzip > backup_$(date +%Y%m%d).sql.gz

# 복원
psql -U aicontest_user aicontest < backup.sql
```

### SQLite 백업

```bash
# 파일 복사
cp data/database.db data/database_backup_$(date +%Y%m%d).db

# 또는 SQLite 명령어
sqlite3 data/database.db ".backup data/database_backup.db"
```

## 모니터링

### 유용한 쿼리

```sql
-- 활성 세션 수
SELECT COUNT(*) FROM sessions WHERE expires_at > now() AND revoked_at IS NULL;

-- 대기 중인 Job 수
SELECT COUNT(*) FROM jobs WHERE status = 'PENDING';

-- 팀별 제출 수
SELECT team_id, COUNT(*) FROM submissions GROUP BY team_id;

-- 최근 게임 결과
SELECT result, COUNT(*) FROM games 
WHERE created_at > now() - INTERVAL '1 day'
GROUP BY result;
```

## 트러블슈팅

### 연결 실패

```bash
# PostgreSQL 서비스 확인
sudo systemctl status postgresql

# 연결 테스트
psql -U aicontest_user -d aicontest -h localhost

# 로그 확인
sudo tail -f /var/log/postgresql/postgresql-15-main.log
```

### 스키마 재생성

```bash
# 주의: 모든 데이터 삭제됨!
psql -U aicontest_user -d aicontest
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
\q

# 서버 재실행 (스키마 자동 생성)
uvicorn app.main:app --reload
```

## 참고사항

- **Engine ↔ Server 인증**: Session이 아닌 별도 API Key 사용
- **랭킹 계산**: `games` 테이블에서 집계, 또는 `team_ratings` 캐시 테이블 생성
- **JSONB 활용**: `params`, `stats` 필드로 유연한 확장 가능

