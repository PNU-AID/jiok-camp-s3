# STDIO Protocol v1.2

> 이 문서는 `shared/protocol/stdio_v1.2.md`의 복사본입니다.
> 노션 등 외부 문서로 사용하기 위한 백업입니다.

## 개요
AI 에이전트와 게임 엔진 간 표준 입출력(STDIN/STDOUT) 기반 통신 프로토콜입니다.

## 메시지 형식
모든 메시지는 JSON 한 줄로 전송되며, 개행문자(`\n`)로 구분됩니다.

```json
{"type": "MESSAGE_TYPE", "data": {...}}
```

## 프로토콜 흐름

### 1. READY
**Engine → Agent**

게임 시작 전 에이전트가 준비되었는지 확인합니다.

```json
{"type": "READY"}
```

**Agent → Engine**

```json
{"type": "READY", "name": "MyAgent", "version": "1.0"}
```

### 2. BET (선택적)
**Engine → Agent**

베팅 단계 (게임 규칙에 따라 선택적)

```json
{"type": "BET", "chips": 100}
```

**Agent → Engine**

```json
{"type": "BET", "amount": 50}
```

### 3. GAME_START
**Engine → Agent**

게임 시작 정보 전달

```json
{
  "type": "GAME_START",
  "game_id": "game-12345",
  "player_id": 1,
  "map_width": 10,
  "map_height": 10,
  "max_turns": 100
}
```

### 4. VIEW
**Engine → Agent**

매 턴 현재 게임 상태 전달

```json
{
  "type": "VIEW",
  "turn": 1,
  "player_id": 1,
  "hp": 100,
  "position": {"x": 5, "y": 5},
  "map": [[0, 1, 0], [0, 0, 0], [1, 0, 0]],
  "enemies": [{"id": 2, "hp": 100, "position": {"x": 8, "y": 8}}]
}
```

**Agent → Engine**

에이전트는 액션을 응답합니다.

```json
{"type": "ACTION", "action": "MOVE_UP"}
```

또는

```json
{"type": "ACTION", "action": "ATTACK", "target": {"x": 8, "y": 8}}
```

### 5. RESULT
**Engine → Agent**

게임 종료 시 결과 전달

```json
{
  "type": "RESULT",
  "winner": 1,
  "result": "WIN",
  "final_score": 1500,
  "total_turns": 45
}
```

### 6. END
**Engine → Agent**

세션 종료

```json
{"type": "END"}
```

## 제약사항
- 각 턴당 응답 제한 시간: 1초
- 제한 시간 초과 시 자동 패배
- 잘못된 JSON 형식 전송 시 자동 패배
- 유효하지 않은 액션 전송 시 자동 패배

## 시퀀스 다이어그램

```
Engine                          Agent
  |                               |
  |-------- READY --------------->|
  |<------- READY ---------------|
  |                               |
  |------ GAME_START ------------>|
  |                               |
  |-------- VIEW ---------------->|  (턴 1)
  |<------- ACTION --------------|
  |                               |
  |-------- VIEW ---------------->|  (턴 2)
  |<------- ACTION --------------|
  |                               |
  |          ...                  |
  |                               |
  |------- RESULT --------------->|
  |-------- END ----------------->|
  |                               |
```

## 에러 처리
TODO: 에러 메시지 프로토콜 추가

## 버전 히스토리
- v1.2: 현재 버전
- v1.1: BET 단계 추가
- v1.0: 초기 버전

