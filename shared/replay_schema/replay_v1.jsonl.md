# Replay Schema v1 (JSONL)

## 개요
게임 리플레이는 JSONL(JSON Lines) 형식으로 저장됩니다. 각 줄은 하나의 이벤트를 나타냅니다.

## 파일 형식
- 파일 확장자: `.jsonl`
- 인코딩: UTF-8
- 각 줄은 독립적인 JSON 객체

## 이벤트 타입

### 1. GAME_INIT
게임 초기 상태

```json
{
  "event": "GAME_INIT",
  "timestamp": "2026-01-09T10:00:00Z",
  "game_id": "game-12345",
  "players": [
    {"id": 1, "name": "Agent1", "submission_id": "sub-001"},
    {"id": 2, "name": "Agent2", "submission_id": "sub-002"}
  ],
  "map": {
    "width": 10,
    "height": 10,
    "tiles": [[0, 1, 0], [0, 0, 0]]
  },
  "config": {
    "max_turns": 100,
    "turn_timeout": 1.0
  }
}
```

### 2. TURN_START
턴 시작

```json
{
  "event": "TURN_START",
  "timestamp": "2026-01-09T10:00:01Z",
  "turn": 1
}
```

### 3. ACTION
플레이어 액션

```json
{
  "event": "ACTION",
  "timestamp": "2026-01-09T10:00:01.500Z",
  "turn": 1,
  "player_id": 1,
  "action": "MOVE_UP",
  "params": {}
}
```

### 4. STATE_UPDATE
상태 업데이트

```json
{
  "event": "STATE_UPDATE",
  "timestamp": "2026-01-09T10:00:01.600Z",
  "turn": 1,
  "players": [
    {"id": 1, "hp": 100, "position": {"x": 5, "y": 4}},
    {"id": 2, "hp": 95, "position": {"x": 8, "y": 8}}
  ]
}
```

### 5. TURN_END
턴 종료

```json
{
  "event": "TURN_END",
  "timestamp": "2026-01-09T10:00:02Z",
  "turn": 1
}
```

### 6. GAME_END
게임 종료

```json
{
  "event": "GAME_END",
  "timestamp": "2026-01-09T10:05:00Z",
  "winner": 1,
  "result": "WIN",
  "final_scores": [
    {"player_id": 1, "score": 1500},
    {"player_id": 2, "score": 800}
  ],
  "total_turns": 45
}
```

## 예시 파일

```jsonl
{"event": "GAME_INIT", "timestamp": "2026-01-09T10:00:00Z", "game_id": "game-001", "players": [...]}
{"event": "TURN_START", "timestamp": "2026-01-09T10:00:01Z", "turn": 1}
{"event": "ACTION", "timestamp": "2026-01-09T10:00:01.500Z", "turn": 1, "player_id": 1, "action": "MOVE_UP"}
{"event": "STATE_UPDATE", "timestamp": "2026-01-09T10:00:01.600Z", "turn": 1, "players": [...]}
{"event": "TURN_END", "timestamp": "2026-01-09T10:00:02Z", "turn": 1}
{"event": "GAME_END", "timestamp": "2026-01-09T10:05:00Z", "winner": 1, "result": "WIN"}
```

## TODO
- [ ] 게임 규칙에 맞는 실제 이벤트 스키마 확정
- [ ] 압축 형식 지원 (.jsonl.gz)
- [ ] 검증 도구 작성

