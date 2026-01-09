-- ============================================================
-- AID Jiok Camp (Season 3) - PostgreSQL DDL (Session-based Auth)
-- Assumptions:
--  - 1 job == 1 game (single run)
--  - BO3/BOx is represented as a "match" that references multiple games
--  - replay.jsonl stored in filesystem/object storage; DB keeps metadata/path only
-- ============================================================

BEGIN;

-- ----------------------------
-- 1) Enum types
-- ----------------------------
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'user_role') THEN
    CREATE TYPE user_role AS ENUM ('ADMIN', 'MEMBER');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'team_role') THEN
    CREATE TYPE team_role AS ENUM ('LEADER', 'MEMBER');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'submission_language') THEN
    CREATE TYPE submission_language AS ENUM ('PYTHON', 'CPP');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'submission_status') THEN
    CREATE TYPE submission_status AS ENUM ('UPLOADED', 'QUEUED', 'BUILT', 'FAILED', 'EVALUATED');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'job_type') THEN
    CREATE TYPE job_type AS ENUM ('EVAL_BASELINE', 'HEAD_TO_HEAD', 'TOURNAMENT_GAME');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'job_status') THEN
    CREATE TYPE job_status AS ENUM ('PENDING', 'RUNNING', 'DONE', 'FAILED', 'CANCELED');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'game_result') THEN
    CREATE TYPE game_result AS ENUM ('A_WIN', 'B_WIN', 'DRAW', 'ERROR');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'game_end_reason') THEN
    CREATE TYPE game_end_reason AS ENUM ('GOAL', 'TIMEOUT', 'INVALID_IO', 'CRASH', 'INTERNAL_ERROR');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'replay_format') THEN
    CREATE TYPE replay_format AS ENUM ('JSONL_V1');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'match_status') THEN
    CREATE TYPE match_status AS ENUM ('PENDING', 'RUNNING', 'DONE', 'CANCELED');
  END IF;
END $$;

-- ----------------------------
-- 2) Core entities: teams, users, sessions
-- ----------------------------
-- Teams (create without active_submission_id first to avoid circular FK)
CREATE TABLE IF NOT EXISTS teams (
  id                BIGSERIAL PRIMARY KEY,
  name              TEXT NOT NULL UNIQUE,
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Users
CREATE TABLE IF NOT EXISTS users (
  id                BIGSERIAL PRIMARY KEY,
  username          TEXT NOT NULL UNIQUE,
  password_hash     TEXT NOT NULL,
  role              user_role NOT NULL DEFAULT 'MEMBER',
  team_id           BIGINT NULL REFERENCES teams(id) ON DELETE SET NULL,
  is_active         BOOLEAN NOT NULL DEFAULT TRUE,
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  last_login_at     TIMESTAMPTZ NULL
);

-- Sessions (cookie session token stored server-side)
CREATE TABLE IF NOT EXISTS sessions (
  id                BIGSERIAL PRIMARY KEY,
  user_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  session_token     TEXT NOT NULL UNIQUE, -- store a strong random token (NOT JWT)
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  expires_at        TIMESTAMPTZ NOT NULL,
  revoked_at        TIMESTAMPTZ NULL,
  user_agent        TEXT NULL,
  ip_addr           INET NULL,
  CONSTRAINT sessions_expires_after_created CHECK (expires_at > created_at)
);

CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_expires_at ON sessions(expires_at);

-- ----------------------------
-- 3) Team membership (recommended even if users.team_id exists)
-- ----------------------------
CREATE TABLE IF NOT EXISTS team_members (
  team_id           BIGINT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
  user_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  team_role         team_role NOT NULL DEFAULT 'MEMBER',
  joined_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (team_id, user_id)
);

CREATE INDEX IF NOT EXISTS idx_team_members_user_id ON team_members(user_id);

-- ----------------------------
-- 4) Submissions (main.py or main.cpp only)
-- ----------------------------
CREATE TABLE IF NOT EXISTS submissions (
  id                BIGSERIAL PRIMARY KEY,
  team_id           BIGINT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
  user_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE SET NULL,
  language          submission_language NOT NULL,
  filename          TEXT NOT NULL,                 -- must be 'main.py' or 'main.cpp' (validated at app level)
  file_path         TEXT NOT NULL,                 -- server storage path or object key
  file_sha256       CHAR(64) NOT NULL,
  status            submission_status NOT NULL DEFAULT 'UPLOADED',
  message           TEXT NULL,                     -- optional short note / fail reason summary
  build_log_path    TEXT NULL,                     -- optional path to build/run log
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_submissions_team_created ON submissions(team_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_submissions_sha256 ON submissions(file_sha256);

-- Now add teams.active_submission_id (FK to submissions)
ALTER TABLE teams
  ADD COLUMN IF NOT EXISTS active_submission_id BIGINT NULL;

-- FK constraint added in separate step to avoid create-order issues
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint WHERE conname = 'fk_teams_active_submission'
  ) THEN
    ALTER TABLE teams
      ADD CONSTRAINT fk_teams_active_submission
      FOREIGN KEY (active_submission_id)
      REFERENCES submissions(id)
      ON DELETE SET NULL;
  END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_teams_active_submission ON teams(active_submission_id);

-- ----------------------------
-- 5) Job queue (engine pulls jobs; 1 job == 1 game)
-- ----------------------------
CREATE TABLE IF NOT EXISTS jobs (
  id                BIGSERIAL PRIMARY KEY,
  job_type          job_type NOT NULL,
  status            job_status NOT NULL DEFAULT 'PENDING',
  priority          INT NOT NULL DEFAULT 0,
  submission_a_id   BIGINT NOT NULL REFERENCES submissions(id) ON DELETE RESTRICT,
  submission_b_id   BIGINT NULL REFERENCES submissions(id) ON DELETE RESTRICT, -- null for baseline
  baseline_version  TEXT NULL,                                                -- e.g., "baseline_v1"
  seed              INT NOT NULL,
  params            JSONB NOT NULL DEFAULT '{}'::jsonb,  -- map size, vision, rules_version, etc.
  lease_owner       TEXT NULL,             -- engine worker id/name
  lease_until       TIMESTAMPTZ NULL,       -- for reclaiming stuck RUNNING jobs
  attempt           INT NOT NULL DEFAULT 0,
  error_reason      TEXT NULL,
  engine_log_path   TEXT NULL,
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  started_at        TIMESTAMPTZ NULL,
  finished_at       TIMESTAMPTZ NULL
);

CREATE INDEX IF NOT EXISTS idx_jobs_pickup
  ON jobs(status, priority DESC, created_at ASC);
CREATE INDEX IF NOT EXISTS idx_jobs_lease_until
  ON jobs(lease_until);
CREATE INDEX IF NOT EXISTS idx_jobs_submission_a ON jobs(submission_a_id);
CREATE INDEX IF NOT EXISTS idx_jobs_submission_b ON jobs(submission_b_id);

-- ----------------------------
-- 6) Games (results) + replay metadata
-- ----------------------------
CREATE TABLE IF NOT EXISTS games (
  id                BIGSERIAL PRIMARY KEY,
  job_id            BIGINT NOT NULL UNIQUE REFERENCES jobs(id) ON DELETE CASCADE,
  submission_a_id   BIGINT NOT NULL REFERENCES submissions(id) ON DELETE RESTRICT,
  submission_b_id   BIGINT NULL REFERENCES submissions(id) ON DELETE RESTRICT,
  seed              INT NOT NULL,
  turns             INT NOT NULL DEFAULT 0,
  result            game_result NOT NULL,
  end_reason        game_end_reason NOT NULL DEFAULT 'INTERNAL_ERROR',
  stats             JSONB NULL,          -- optional: extra info for UI/ranking
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_games_created_at ON games(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_games_sub_a_created ON games(submission_a_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_games_sub_b_created ON games(submission_b_id, created_at DESC);

CREATE TABLE IF NOT EXISTS replays (
  id                BIGSERIAL PRIMARY KEY,
  game_id            BIGINT NOT NULL UNIQUE REFERENCES games(id) ON DELETE CASCADE,
  format            replay_format NOT NULL DEFAULT 'JSONL_V1',
  path              TEXT NOT NULL,        -- replay.jsonl path/object key
  size_bytes        BIGINT NOT NULL DEFAULT 0,
  sha256            CHAR(64) NOT NULL,
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_replays_sha256 ON replays(sha256);

-- ----------------------------
-- 7) Matches (BO3/BOx) for tournament / main stage
-- ----------------------------
CREATE TABLE IF NOT EXISTS matches (
  id                BIGSERIAL PRIMARY KEY,
  -- Match participants are teams (not submissions).
  -- The active submission used at run-time is resolved when creating jobs,
  -- and the used submission ids are stored in jobs/games.
  team_a_id         BIGINT NOT NULL REFERENCES teams(id) ON DELETE RESTRICT,
  team_b_id         BIGINT NOT NULL REFERENCES teams(id) ON DELETE RESTRICT,
  status            match_status NOT NULL DEFAULT 'PENDING',
  best_of           INT NOT NULL DEFAULT 3,
  rule_set          TEXT NOT NULL DEFAULT 'default', -- e.g., "season3_v1"
  params            JSONB NOT NULL DEFAULT '{}'::jsonb, -- match-level params (vision, bet rules, etc.)
  winner_team_id    BIGINT NULL REFERENCES teams(id) ON DELETE SET NULL,
  created_by_user_id BIGINT NULL REFERENCES users(id) ON DELETE SET NULL,
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  started_at        TIMESTAMPTZ NULL,
  finished_at       TIMESTAMPTZ NULL,
  CONSTRAINT matches_best_of_positive CHECK (best_of >= 1),
  CONSTRAINT matches_distinct_teams CHECK (team_a_id <> team_b_id)
);

CREATE INDEX IF NOT EXISTS idx_matches_status_created ON matches(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_matches_team_a ON matches(team_a_id);
CREATE INDEX IF NOT EXISTS idx_matches_team_b ON matches(team_b_id);

-- Link: which games belong to which match (order matters: game_no)
CREATE TABLE IF NOT EXISTS match_games (
  id                BIGSERIAL PRIMARY KEY,
  match_id          BIGINT NOT NULL REFERENCES matches(id) ON DELETE CASCADE,
  game_id           BIGINT NOT NULL UNIQUE REFERENCES games(id) ON DELETE CASCADE,
  game_no           INT NOT NULL,   -- 1..N within this match (including sudden death)
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT match_games_game_no_positive CHECK (game_no >= 1),
  CONSTRAINT match_games_unique_no UNIQUE (match_id, game_no)
);

CREATE INDEX IF NOT EXISTS idx_match_games_match_id ON match_games(match_id);

-- ----------------------------
-- 8) Rate limit events (optional but useful)
-- ----------------------------
CREATE TABLE IF NOT EXISTS rate_limit_events (
  id                BIGSERIAL PRIMARY KEY,
  team_id           BIGINT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
  user_id           BIGINT NULL REFERENCES users(id) ON DELETE SET NULL,
  event_type        TEXT NOT NULL, -- e.g., 'SUBMIT'
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_rate_limit_team_event_time
  ON rate_limit_events(team_id, event_type, created_at DESC);

-- ----------------------------
-- 9) Seed data: test accounts and team
-- ----------------------------
-- Test admin user (password: admin123)
INSERT INTO users (username, password_hash, role, is_active)
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO', 'ADMIN', TRUE)
ON CONFLICT (username) DO NOTHING;

-- Test team
INSERT INTO teams (name)
VALUES ('TestTeam')
ON CONFLICT (name) DO NOTHING;

-- Test user (password: test123) with team
INSERT INTO users (username, password_hash, role, team_id, is_active)
SELECT 'testuser', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU2S8jM0MlqO', 'MEMBER', t.id, TRUE
FROM teams t
WHERE t.name = 'TestTeam'
ON CONFLICT (username) DO NOTHING;

-- Add testuser to team_members as LEADER
INSERT INTO team_members (team_id, user_id, team_role)
SELECT t.id, u.id, 'LEADER'
FROM teams t, users u
WHERE t.name = 'TestTeam' AND u.username = 'testuser'
ON CONFLICT (team_id, user_id) DO NOTHING;

COMMIT;

-- ============================================================
-- Notes:
-- - Ranking can be derived from games + submissions.team_id aggregation,
--   or later cached into a team_ratings table (Elo/TrueSkill).
-- - Engine <-> Server auth (service-to-service) is NOT handled by sessions;
--   implement a separate API key/header token for /api/jobs/* endpoints.
-- ============================================================

