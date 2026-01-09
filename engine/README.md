# Engine - 시뮬레이션/채점 서버

## 개요
제출된 코드를 빌드/실행하고 게임을 시뮬레이션하여 결과를 생성하는 엔진 서버입니다.

## 주요 기능
- Python/C++ 코드 빌드
- 에이전트 프로세스 실행 및 통신 (STDIO v1.2 프로토콜)
- 게임 시뮬레이션 및 규칙 적용
- 리플레이 생성 (JSONL 형식)
- Job Queue에서 작업 가져오기 (worker)

## 기술 스택
- Python 3.11+
- FastAPI
- subprocess (프로세스 실행)
- asyncio (비동기 처리)

## 실행 방법

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. Engine API 서버 실행

```bash
# 개발 모드
uvicorn app.main:app --reload --port 8001

# 또는
python -m uvicorn app.main:app --reload --port 8001
```

### 3. Worker 실행 (별도 터미널)

```bash
# Worker 루프 실행
python -m app.worker.loop
```

Worker는 1초마다 server에서 job을 가져와서 처리합니다.

### 3. 로컬 테스트 (더미 job 실행)

```python
from app.game.mapgen import generate_map
from app.game.replay import ReplayWriter

# 맵 생성 테스트
game_map = generate_map(width=10, height=10)
print(game_map)

# TODO: 실제 duel 실행 테스트
```

## 프로젝트 구조

```
engine/
├─ app/
│   ├─ main.py              # FastAPI 엔트리포인트
│   ├─ settings.py          # 설정
│   ├─ api/
│   │   └─ health.py        # Health check
│   ├─ builder/             # 코드 빌드
│   │   ├─ python.py
│   │   └─ cpp.py
│   ├─ runner/              # 프로세스 실행
│   │   ├─ process.py       # subprocess 유틸
│   │   └─ duel.py          # 1v1 대결 실행
│   ├─ game/                # 게임 로직
│   │   ├─ mapgen.py        # 맵 생성
│   │   ├─ rules.py         # 게임 규칙
│   │   ├─ protocol.py      # STDIO 프로토콜
│   │   └─ replay.py        # 리플레이 작성
│   ├─ worker/              # Job Queue worker
│   │   └─ loop.py
│   └─ storage/             # 파일 저장
│       └─ files.py
├─ tests/
└─ data/                    # 런타임 데이터 (gitignore)
    └─ workdir/
```

## 제출 실행 규칙

### Python
```bash
python3 main.py
```

### C++
```bash
g++ -O2 -std=c++20 main.cpp -o agent
./agent
```

## 게임 프로토콜
STDIO v1.2 프로토콜 사용. 자세한 내용은 `shared/protocol/stdio_v1.2.md` 참조.

## 리플레이 형식
JSONL 형식. 자세한 내용은 `shared/replay_schema/replay_v1.jsonl.md` 참조.

## TODO
- [ ] 실제 게임 규칙 구현
- [ ] STDIO 프로토콜 완전 구현
- [ ] 타임아웃 처리 강화
- [ ] 보안 샌드박스 (Docker, chroot 등)
- [ ] 멀티 게임 동시 실행
- [ ] 메모리 제한 적용
- [ ] 에러 핸들링 강화
- [ ] 로깅 및 모니터링

