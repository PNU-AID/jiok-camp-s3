-- AI Game Contest Platform Database Schema
-- PostgreSQL / SQLite 호환

-- 사용자 테이블
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- SQLite
    -- id SERIAL PRIMARY KEY,  -- PostgreSQL
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,  -- bcrypt 해시
    email VARCHAR(255) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- 세션 테이블 (필수)
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- SQLite
    -- id SERIAL PRIMARY KEY,  -- PostgreSQL
    session_token VARCHAR(255) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_accessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(50),
    user_agent TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_sessions_token ON sessions(session_token);
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);

-- 팀 테이블
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    max_members INTEGER DEFAULT 3,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 팀 멤버 테이블
CREATE TABLE IF NOT EXISTS team_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    role VARCHAR(20) DEFAULT 'member',  -- 'leader', 'member'
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(team_id, user_id)
);

CREATE INDEX idx_team_members_team_id ON team_members(team_id);
CREATE INDEX idx_team_members_user_id ON team_members(user_id);

-- 제출 테이블
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    filename VARCHAR(255) NOT NULL,
    language VARCHAR(20) NOT NULL,  -- 'python', 'cpp'
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'uploaded',  -- 'uploaded', 'building', 'ready', 'failed'
    is_main BOOLEAN DEFAULT FALSE,
    build_log TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_submissions_user_id ON submissions(user_id);
CREATE INDEX idx_submissions_status ON submissions(status);
CREATE INDEX idx_submissions_is_main ON submissions(is_main);

-- 작업 큐 테이블
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_type VARCHAR(50) NOT NULL,  -- 'match', 'evaluation', 'tournament'
    status VARCHAR(20) DEFAULT 'pending',  -- 'pending', 'claimed', 'running', 'completed', 'failed'
    priority INTEGER DEFAULT 0,
    submission_ids TEXT,  -- JSON array of submission IDs
    config TEXT,  -- JSON configuration
    result TEXT,  -- JSON result
    claimed_by VARCHAR(100),  -- worker identifier
    claimed_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_priority ON jobs(priority);
CREATE INDEX idx_jobs_created_at ON jobs(created_at);

-- 게임 테이블 (개별 게임 결과)
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id VARCHAR(100) UNIQUE NOT NULL,
    player1_submission_id INTEGER NOT NULL,
    player2_submission_id INTEGER NOT NULL,
    winner INTEGER,  -- 1, 2, or 0 (draw)
    result VARCHAR(20),  -- 'WIN', 'LOSE', 'DRAW', 'ERROR', 'TIMEOUT'
    player1_hp INTEGER,
    player2_hp INTEGER,
    total_turns INTEGER,
    replay_path VARCHAR(500),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (player1_submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
    FOREIGN KEY (player2_submission_id) REFERENCES submissions(id) ON DELETE CASCADE
);

CREATE INDEX idx_games_game_id ON games(game_id);
CREATE INDEX idx_games_player1 ON games(player1_submission_id);
CREATE INDEX idx_games_player2 ON games(player2_submission_id);

-- 매치 테이블 (BO3 등 여러 게임 묶음)
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_type VARCHAR(20) DEFAULT 'bo3',  -- 'bo3', 'bo5', 'single'
    player1_submission_id INTEGER NOT NULL,
    player2_submission_id INTEGER NOT NULL,
    player1_wins INTEGER DEFAULT 0,
    player2_wins INTEGER DEFAULT 0,
    winner INTEGER,  -- 1, 2, or 0 (draw)
    status VARCHAR(20) DEFAULT 'pending',  -- 'pending', 'in_progress', 'completed'
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (player1_submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
    FOREIGN KEY (player2_submission_id) REFERENCES submissions(id) ON DELETE CASCADE
);

CREATE INDEX idx_matches_status ON matches(status);
CREATE INDEX idx_matches_player1 ON matches(player1_submission_id);
CREATE INDEX idx_matches_player2 ON matches(player2_submission_id);

-- 매치-게임 연결 테이블
CREATE TABLE IF NOT EXISTS match_games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    game_number INTEGER NOT NULL,  -- 1, 2, 3 (BO3의 경우)
    FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE,
    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    UNIQUE(match_id, game_number)
);

CREATE INDEX idx_match_games_match_id ON match_games(match_id);
CREATE INDEX idx_match_games_game_id ON match_games(game_id);

-- 리더보드 캐시 테이블 (성능 최적화용)
CREATE TABLE IF NOT EXISTS leaderboard_cache (
    user_id INTEGER PRIMARY KEY,
    submission_id INTEGER NOT NULL,
    score REAL DEFAULT 0.0,
    wins INTEGER DEFAULT 0,
    losses INTEGER DEFAULT 0,
    draws INTEGER DEFAULT 0,
    total_games INTEGER DEFAULT 0,
    rank INTEGER,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
);

CREATE INDEX idx_leaderboard_score ON leaderboard_cache(score DESC);
CREATE INDEX idx_leaderboard_rank ON leaderboard_cache(rank);

-- 레이트 리밋 테이블 (제출 제한 등)
CREATE TABLE IF NOT EXISTS rate_limits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,  -- 'submission', 'login_attempt'
    count INTEGER DEFAULT 1,
    reset_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(user_id, action)
);

CREATE INDEX idx_rate_limits_user_action ON rate_limits(user_id, action);
CREATE INDEX idx_rate_limits_reset_at ON rate_limits(reset_at);

-- 토너먼트 테이블 (선택적, 추후 확장)
CREATE TABLE IF NOT EXISTS tournaments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    tournament_type VARCHAR(20) DEFAULT 'round_robin',  -- 'round_robin', 'elimination', 'swiss'
    status VARCHAR(20) DEFAULT 'upcoming',  -- 'upcoming', 'registration', 'running', 'completed'
    max_participants INTEGER,
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    config TEXT,  -- JSON configuration
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 초기 관리자 계정 생성 (비밀번호: admin123 - 실제로는 변경 필요)
-- bcrypt 해시: $2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO
INSERT OR IGNORE INTO users (username, password_hash, email, display_name, is_admin)
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO', 'admin@example.com', 'Administrator', TRUE);

-- 테스트 사용자 (비밀번호: test123)
INSERT OR IGNORE INTO users (username, password_hash, email, display_name)
VALUES ('testuser', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO', 'test@example.com', 'Test User');

