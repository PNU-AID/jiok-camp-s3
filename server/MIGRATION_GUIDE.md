# PostgreSQL 마이그레이션 가이드

## 개요

이 프로젝트는 PostgreSQL을 메인 데이터베이스로 사용합니다.
개발 환경에서는 SQLite도 지원하지만, 프로덕션에서는 PostgreSQL을 사용하세요.

## 빠른 시작 (PostgreSQL)

### 1. PostgreSQL 설치

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### macOS (Homebrew)
```bash
brew install postgresql@15
brew services start postgresql@15
```

#### Windows
[PostgreSQL 공식 웹사이트](https://www.postgresql.org/download/windows/)에서 설치

### 2. 데이터베이스 및 사용자 생성

```bash
# PostgreSQL 사용자로 전환
sudo -u postgres psql

# 또는 macOS/Windows
psql postgres
```

```sql
-- 데이터베이스 생성
CREATE DATABASE aicontest;

-- 사용자 생성
CREATE USER aicontest_user WITH PASSWORD 'your_secure_password';

-- 권한 부여
GRANT ALL PRIVILEGES ON DATABASE aicontest TO aicontest_user;

-- PostgreSQL 15+ 추가 권한
\c aicontest
GRANT ALL ON SCHEMA public TO aicontest_user;

-- 종료
\q
```

### 3. 환경 설정

#### 방법 1: 환경 변수
```bash
export DATABASE_TYPE=postgresql
export DATABASE_URL="postgresql://aicontest_user:your_password@localhost:5432/aicontest"
export SESSION_SECRET_KEY=$(openssl rand -hex 32)
```

#### 방법 2: .env 파일 생성
```bash
cat > server/.env << 'EOF'
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:your_password@localhost:5432/aicontest
SESSION_SECRET_KEY=CHANGE_THIS_TO_RANDOM_STRING
SESSION_SECURE=false
EOF
```

**중요**: `your_password`를 실제 비밀번호로 변경하세요!

### 4. 의존성 설치

```bash
cd server
pip install -r requirements.txt
```

`psycopg2-binary`가 자동으로 설치됩니다.

### 5. 서버 실행

```bash
uvicorn app.main:app --reload --port 8000
```

서버가 시작되면서 자동으로:
- PostgreSQL 스키마 생성
- ENUM 타입 생성
- 테이블 및 인덱스 생성
- 테스트 계정 생성 (`admin` / `testuser`)

### 6. 확인

```bash
# 다른 터미널에서
psql -U aicontest_user -d aicontest

-- 테이블 확인
\dt

-- 사용자 확인
SELECT username, role, is_active FROM users;

-- 종료
\q
```

## 개발 환경에서 SQLite 사용

PostgreSQL 설정이 어렵다면 SQLite로 빠르게 시작할 수 있습니다:

```bash
# .env 파일 또는 환경 변수
DATABASE_TYPE=sqlite
DATABASE_URL=./data/database.db

# 서버 실행
uvicorn app.main:app --reload
```

**주의**: SQLite는 개발용으로만 사용하세요. 프로덕션에서는 PostgreSQL을 사용해야 합니다.

## 기존 SQLite에서 PostgreSQL로 마이그레이션

### 1. SQLite 데이터 내보내기

```bash
# SQLite DB 백업
sqlite3 data/database.db .dump > sqlite_dump.sql
```

### 2. PostgreSQL 준비

위의 "빠른 시작" 단계를 따라 PostgreSQL을 설정합니다.

### 3. 데이터 변환

SQLite 덤프를 PostgreSQL 형식으로 변환해야 합니다. 주요 차이점:

```sql
-- SQLite
AUTOINCREMENT → SERIAL (자동 변환됨)
TEXT → TEXT (호환)
INTEGER → INTEGER 또는 BIGINT
TIMESTAMP → TIMESTAMPTZ

-- SQLite 특수 문법 제거
BEGIN TRANSACTION; → BEGIN;
COMMIT; → COMMIT;
```

### 4. 수동 마이그레이션 스크립트

```python
# migrate_to_postgresql.py
import sqlite3
import psycopg2
from psycopg2.extras import execute_values

# SQLite 연결
sqlite_conn = sqlite3.connect('data/database.db')
sqlite_conn.row_factory = sqlite3.Row
sqlite_cur = sqlite_conn.cursor()

# PostgreSQL 연결
pg_conn = psycopg2.connect(
    "postgresql://aicontest_user:password@localhost:5432/aicontest"
)
pg_cur = pg_conn.cursor()

# 사용자 마이그레이션
sqlite_cur.execute("SELECT * FROM users")
users = sqlite_cur.fetchall()

for user in users:
    pg_cur.execute("""
        INSERT INTO users (username, password_hash, role, is_active, created_at)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (username) DO NOTHING
    """, (
        user['username'],
        user['password_hash'],
        user['role'] if 'role' in user.keys() else 'MEMBER',
        user['is_active'],
        user['created_at']
    ))

# 세션은 마이그레이션하지 않음 (새로 로그인)

pg_conn.commit()
print("Migration completed!")
```

### 5. 설정 변경

```bash
# .env 파일 업데이트
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://aicontest_user:password@localhost:5432/aicontest
```

### 6. 서버 재시작

```bash
uvicorn app.main:app --reload
```

## 트러블슈팅

### 연결 실패: "connection refused"

```bash
# PostgreSQL 서비스 확인
sudo systemctl status postgresql

# 재시작
sudo systemctl restart postgresql

# 로그 확인
sudo tail -f /var/log/postgresql/postgresql-15-main.log
```

### 인증 실패: "password authentication failed"

```bash
# PostgreSQL 설정 확인
sudo nano /etc/postgresql/15/main/pg_hba.conf

# 다음 줄이 있는지 확인:
# local   all   all   md5
# host    all   all   127.0.0.1/32   md5

# 저장 후 재시작
sudo systemctl restart postgresql
```

### 권한 오류: "permission denied for schema public"

```sql
-- psql로 접속
sudo -u postgres psql aicontest

-- 권한 부여
GRANT ALL ON SCHEMA public TO aicontest_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO aicontest_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO aicontest_user;
```

### 테이블이 생성되지 않음

서버 로그 확인:
```bash
uvicorn app.main:app --reload --log-level debug
```

수동 스키마 실행:
```bash
psql -U aicontest_user -d aicontest -f server/app/database/schema_postgresql.sql
```

### 포트 충돌 (5432)

```bash
# 다른 포트 사용
# PostgreSQL 설정 변경: /etc/postgresql/15/main/postgresql.conf
# port = 5433

# 연결 문자열 변경
DATABASE_URL=postgresql://aicontest_user:password@localhost:5433/aicontest
```

## 성능 최적화

### 1. 인덱스 확인

```sql
-- 누락된 인덱스 찾기
SELECT schemaname, tablename, indexname
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
```

### 2. VACUUM 및 ANALYZE

```sql
-- 정기적으로 실행 (주 1회)
VACUUM ANALYZE;
```

### 3. 연결 풀링

프로덕션에서는 PgBouncer 사용 권장:

```bash
sudo apt-get install pgbouncer

# /etc/pgbouncer/pgbouncer.ini 설정
[databases]
aicontest = host=localhost port=5432 dbname=aicontest

[pgbouncer]
listen_port = 6432
listen_addr = 127.0.0.1
auth_type = md5
auth_file = /etc/pgbouncer/userlist.txt
pool_mode = transaction
max_client_conn = 100
default_pool_size = 20
```

연결 문자열 변경:
```
DATABASE_URL=postgresql://aicontest_user:password@localhost:6432/aicontest
```

## 백업 및 복구

### 정기 백업

```bash
# 전체 백업
pg_dump -U aicontest_user aicontest > backup_$(date +%Y%m%d_%H%M%S).sql

# 압축 백업
pg_dump -U aicontest_user aicontest | gzip > backup_$(date +%Y%m%d_%H%M%S).sql.gz

# Cron 설정 (매일 새벽 3시)
0 3 * * * pg_dump -U aicontest_user aicontest | gzip > /backups/aicontest_$(date +\%Y\%m\%d).sql.gz
```

### 복구

```bash
# SQL 파일에서 복구
psql -U aicontest_user aicontest < backup.sql

# 압축 파일에서 복구
gunzip -c backup.sql.gz | psql -U aicontest_user aicontest
```

## 보안 체크리스트

- [ ] PostgreSQL 비밀번호 강력하게 설정
- [ ] `pg_hba.conf`에서 로컬만 접속 허용
- [ ] PostgreSQL을 외부에서 접근 불가능하게 설정 (방화벽)
- [ ] 정기 백업 설정
- [ ] SSL/TLS 연결 사용 (프로덕션)
- [ ] `.env` 파일 권한 제한 (`chmod 600`)
- [ ] SESSION_SECRET_KEY 강력한 랜덤 값 사용

## 참고 자료

- [PostgreSQL 공식 문서](https://www.postgresql.org/docs/)
- [psycopg2 문서](https://www.psycopg.org/docs/)
- [PostgreSQL 튜닝 가이드](https://wiki.postgresql.org/wiki/Performance_Optimization)

