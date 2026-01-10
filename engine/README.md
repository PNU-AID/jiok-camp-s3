# Engine - 게임 시뮬레이션 서버

게임 진행 및 채점을 담당하는 엔진 컴포넌트입니다.

## 구조

```
engine/
├── app/
│   ├── game/              # 게임 엔진 코어
│   │   ├── world.py       # 맵 생성, 게임 로직
│   │   ├── runner.py      # AI 프로세스 실행
│   │   ├── protocol.py    # STDIO v1.2 통신
│   │   ├── replay.py      # Replay JSONL 작성
│   │   └── engine_core.py # 메인 게임 루프
│   ├── sample_ai/         # 샘플 AI
│   │   ├── main.py        # 기본 (STAY)
│   │   ├── random_walk.py # 랜덤 이동
│   │   └── goal_seeker.py # 골 탐색 (BFS)
│   └── worker/
│       └── loop.py        # Worker 루프
├── data/                  # 런타임 데이터
│   ├── replays/          # 리플레이 파일
│   ├── logs/             # AI stderr 로그
│   └── workdir/          # 임시 작업 디렉토리
├── test_local_game.py    # 로컬 테스트 스크립트
└── README.md
```

## 실행 방법

### 1. 로컬 게임 테스트 (샘플 AI)

```bash
cd engine
python test_local_game.py
```

`goal_seeker.py` vs `random_walk.py` 대결을 실행하고 결과를 출력합니다.

### 1-1. Replay 시각화

게임이 끝난 후 생성된 `replay.jsonl`을 시각화:

```bash
# 정적 플롯 (맵 + 경로, 거리 그래프)
python visualize_replay.py data/replays/job_99999/replay.jsonl

# 애니메이션 (인터랙티브)
python visualize_replay.py data/replays/job_99999/replay.jsonl --animate

# GIF 저장
python visualize_replay.py data/replays/job_99999/replay.jsonl --save-gif output.gif

# MP4 저장 (ffmpeg 필요)
python visualize_replay.py data/replays/job_99999/replay.jsonl --save-mp4 output.mp4 --fps 10
```

**요구사항**: `numpy`, `matplotlib`, `pillow` (GIF용)
```bash
pip install numpy matplotlib pillow
```

### 2. Worker 실행 (Server 연동)

```bash
cd engine
python -m app.worker.loop
```

Server에서 job을 가져와서 실제 게임을 실행합니다.

### 3. 직접 게임 실행

```bash
cd engine
python -m app.game.engine_core <ai_path_a> <ai_path_b>

# 예시
python -m app.game.engine_core app/sample_ai/goal_seeker.py app/sample_ai/random_walk.py
```

## 게임 규칙

### STDIO 프로토콜 v1.2

- **READY**: AI 준비 확인 (1초 타임아웃)
- **BET**: 우선권 베팅 (1초 타임아웃)
- **GAME_START**: 게임 시작 알림
- **VIEW**: 관측창 전송 및 행동 요청 (기본 300ms 타임아웃)
- **RESULT**: 행동 결과 전송
- **END**: 게임 종료

### 게임 월드

- **맵**: 랜덤 생성, `#`(벽) `.`(빈칸)
- **목표**: 골에 먼저 도달
- **이동**: 0=STAY, 1=UP, 2=RIGHT, 3=DOWN, 4=LEFT
- **충돌**: 우선권에 따라 처리
- **종료**: 골 도달, 턴 제한, 크래시

### Replay 포맷 v1.0 (JSONL)

- **START**: 맵, 시작 위치, 파라미터
- **BET**: 베팅 결과, 우선권
- **TURN**: 각 턴의 행동, 결과, VIEW 패치
- **END**: 승자, 이유, 턴 수

## TODO (Server 연동)

현재 Worker는 제출 파일 경로를 추론하거나 샘플 AI를 사용합니다.

Server에서 다음 정보를 제공해야 합니다:

1. **Job Claim 응답에 제출 파일 경로 포함**:
   ```json
   {
     "job": {
       "id": 123,
       "submission_id": 456,
       "submission_file_path": "/path/to/main.py",
       ...
     }
   }
   ```

2. 또는 **별도 API 엔드포인트**:
   ```
   GET /api/submissions/{submission_id}/file
   → file_path 반환
   ```

## 의존성

```
fastapi==0.109.0
uvicorn[standard]==0.27.0
requests==2.31.0
```

## 개발 노트

- Python 3.10+ 권장
- AI 프로세스는 별도 subprocess로 실행
- Timeout은 threading으로 구현
- C++ 지원 (g++ 필요)
