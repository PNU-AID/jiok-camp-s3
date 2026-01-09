-- AI Game Contest Platform Database Schema (SQLite)
-- Simplified version for development (compatible with PostgreSQL schema)

-- 팀 테이블
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    active_submission_id INTEGER NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 사용자 테이블
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'MEMBER',  -- 'ADMIN' or 'MEMBER'
    team_id INTEGER NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP NULL,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_team_id ON users(team_id);

-- 세션 테이블
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_token TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    revoked_at TIMESTAMP NULL,
    user_agent TEXT NULL,
    ip_addr TEXT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_expires_at ON sessions(expires_at);

-- 팀 멤버 테이블
CREATE TABLE IF NOT EXISTS team_members (
    team_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    team_role TEXT NOT NULL DEFAULT 'MEMBER',  -- 'LEADER' or 'MEMBER'
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (team_id, user_id),
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_team_members_user_id ON team_members(user_id);

-- 제출 테이블
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    language TEXT NOT NULL,  -- 'PYTHON' or 'CPP'
    filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_sha256 TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'UPLOADED',  -- 'UPLOADED', 'QUEUED', 'BUILT', 'FAILED', 'EVALUATED'
    message TEXT NULL,
    build_log_path TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_submissions_team_created ON submissions(team_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_submissions_sha256 ON submissions(file_sha256);

-- teams.active_submission_id FK 추가 (circular dependency 해결)
-- SQLite는 ALTER TABLE ADD CONSTRAINT를 직접 지원하지 않으므로 체크 생략

-- 작업 큐 테이블 (1 job = 1 game)
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_type TEXT NOT NULL,  -- 'EVAL_BASELINE', 'HEAD_TO_HEAD', 'TOURNAMENT_GAME'
    status TEXT NOT NULL DEFAULT 'PENDING',  -- 'PENDING', 'RUNNING', 'DONE', 'FAILED', 'CANCELED'
    priority INTEGER NOT NULL DEFAULT 0,
    submission_a_id INTEGER NOT NULL,
    submission_b_id INTEGER NULL,
    baseline_version TEXT NULL,
    seed INTEGER NOT NULL,
    params TEXT NOT NULL DEFAULT '{}',  -- JSON
    lease_owner TEXT NULL,
    lease_until TIMESTAMP NULL,
    attempt INTEGER NOT NULL DEFAULT 0,
    error_reason TEXT NULL,
    engine_log_path TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP NULL,
    finished_at TIMESTAMP NULL,
    FOREIGN KEY (submission_a_id) REFERENCES submissions(id) ON DELETE RESTRICT,
    FOREIGN KEY (submission_b_id) REFERENCES submissions(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_jobs_pickup ON jobs(status, priority DESC, created_at ASC);
CREATE INDEX IF NOT EXISTS idx_jobs_lease_until ON jobs(lease_until);
CREATE INDEX IF NOT EXISTS idx_jobs_submission_a ON jobs(submission_a_id);
CREATE INDEX IF NOT EXISTS idx_jobs_submission_b ON jobs(submission_b_id);

-- 게임 테이블 (결과)
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL UNIQUE,
    submission_a_id INTEGER NOT NULL,
    submission_b_id INTEGER NULL,
    seed INTEGER NOT NULL,
    turns INTEGER NOT NULL DEFAULT 0,
    result TEXT NOT NULL,  -- 'A_WIN', 'B_WIN', 'DRAW', 'ERROR'
    end_reason TEXT NOT NULL DEFAULT 'INTERNAL_ERROR',  -- 'GOAL', 'TIMEOUT', 'INVALID_IO', 'CRASH', 'INTERNAL_ERROR'
    stats TEXT NULL,  -- JSON
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (submission_a_id) REFERENCES submissions(id) ON DELETE RESTRICT,
    FOREIGN KEY (submission_b_id) REFERENCES submissions(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_games_created_at ON games(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_games_sub_a_created ON games(submission_a_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_games_sub_b_created ON games(submission_b_id, created_at DESC);

-- 리플레이 테이블
CREATE TABLE IF NOT EXISTS replays (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER NOT NULL UNIQUE,
    format TEXT NOT NULL DEFAULT 'JSONL_V1',
    path TEXT NOT NULL,
    size_bytes INTEGER NOT NULL DEFAULT 0,
    sha256 TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_replays_sha256 ON replays(sha256);

-- 매치 테이블 (BO3/BOx)
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_a_id INTEGER NOT NULL,
    team_b_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING',  -- 'PENDING', 'RUNNING', 'DONE', 'CANCELED'
    best_of INTEGER NOT NULL DEFAULT 3,
    rule_set TEXT NOT NULL DEFAULT 'default',
    params TEXT NOT NULL DEFAULT '{}',  -- JSON
    winner_team_id INTEGER NULL,
    created_by_user_id INTEGER NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP NULL,
    finished_at TIMESTAMP NULL,
    FOREIGN KEY (team_a_id) REFERENCES teams(id) ON DELETE RESTRICT,
    FOREIGN KEY (team_b_id) REFERENCES teams(id) ON DELETE RESTRICT,
    FOREIGN KEY (winner_team_id) REFERENCES teams(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE SET NULL,
    CHECK (best_of >= 1),
    CHECK (team_a_id != team_b_id)
);

CREATE INDEX IF NOT EXISTS idx_matches_status_created ON matches(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_matches_team_a ON matches(team_a_id);
CREATE INDEX IF NOT EXISTS idx_matches_team_b ON matches(team_b_id);

-- 매치-게임 연결 테이블
CREATE TABLE IF NOT EXISTS match_games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL UNIQUE,
    game_no INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE,
    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    CHECK (game_no >= 1),
    UNIQUE(match_id, game_no)
);

CREATE INDEX IF NOT EXISTS idx_match_games_match_id ON match_games(match_id);

-- 레이트 리밋 이벤트 테이블
CREATE TABLE IF NOT EXISTS rate_limit_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_id INTEGER NOT NULL,
    user_id INTEGER NULL,
    event_type TEXT NOT NULL,  -- 'SUBMIT', etc.
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_rate_limit_team_event_time ON rate_limit_events(team_id, event_type, created_at DESC);

-- 초기 데이터 (비밀번호: admin123 / test123)
-- bcrypt 해시: $2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO

-- 관리자
INSERT OR IGNORE INTO users (username, password_hash, role, is_active)
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO', 'ADMIN', 1);

-- 테스트 팀
INSERT OR IGNORE INTO teams (name)
VALUES ('TestTeam');

-- 테스트 사용자 (팀 소속)
INSERT OR IGNORE INTO users (username, password_hash, role, team_id, is_active)
SELECT 'testuser', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO', 'MEMBER', t.id, 1
FROM teams t
WHERE t.name = 'TestTeam';

-- 팀 멤버십 (LEADER)
INSERT OR IGNORE INTO team_members (team_id, user_id, team_role)
SELECT t.id, u.id, 'LEADER'
FROM teams t, users u
WHERE t.name = 'TestTeam' AND u.username = 'testuser';

