# 코드 작성 규칙

## 지원 언어

### Python
- **버전**: Python 3.11
- **파일명**: `main.py`
- **실행 방법**: `python3 main.py`
- **허용 라이브러리**: 표준 라이브러리만 허용
  - `sys`, `json`, `random`, `math`, `collections` 등
  - 외부 라이브러리(numpy, pandas 등)는 사용 불가

### C++
- **버전**: C++20
- **파일명**: `main.cpp`
- **컴파일**: `g++ -O2 -std=c++20 main.cpp -o agent`
- **실행 방법**: `./agent`
- **허용 라이브러리**: STL만 허용

## 파일 제약
- 단일 파일만 제출 가능
- 최대 파일 크기: 100KB
- 인코딩: UTF-8

## 입출력 규칙
- 모든 입출력은 표준 입출력(STDIN/STDOUT)을 통해 이루어짐
- 프로토콜: STDIO v1.2 ([protocol_stdio_v1.2.md](./protocol_stdio_v1.2.md) 참조)
- JSON 형식으로 통신
- 각 메시지는 한 줄로 출력하고 개행문자(`\n`)로 종료
- STDERR는 무시됨 (디버깅용으로만 사용 가능)

## 실행 환경
- OS: Linux (Ubuntu 22.04)
- CPU: 1 코어
- 메모리: 512MB
- 실행 시간 제한: 턴당 1초
- 전체 실행 시간 제한: 5분

## 시간 제한
- 각 턴마다 1초 이내에 응답해야 함
- 초과 시 해당 턴은 `PASS` 액션으로 처리되거나 즉시 패배 처리
- 3회 연속 시간 초과 시 자동 패배

## 금지 사항
- 파일 시스템 접근
- 네트워크 접근
- 외부 프로세스 실행
- 시스템 콜 악용
- 무한 루프 또는 의도적인 지연

## 예제 코드

### Python 예제

```python
import sys
import json

def main():
    # READY
    ready_msg = json.loads(sys.stdin.readline())
    print(json.dumps({"type": "READY", "name": "MyAgent", "version": "1.0"}))
    sys.stdout.flush()
    
    # GAME_START
    game_start = json.loads(sys.stdin.readline())
    player_id = game_start['player_id']
    
    # 게임 루프
    while True:
        line = sys.stdin.readline().strip()
        if not line:
            break
        
        msg = json.loads(line)
        
        if msg['type'] == 'VIEW':
            # 게임 상태 분석 및 액션 선택
            action = {"type": "ACTION", "action": "MOVE_UP"}
            print(json.dumps(action))
            sys.stdout.flush()
        
        elif msg['type'] == 'RESULT':
            # 게임 종료
            break
        
        elif msg['type'] == 'END':
            break

if __name__ == "__main__":
    main()
```

### C++ 예제

```cpp
#include <iostream>
#include <string>
#include <nlohmann/json.hpp> // 주의: 실제로는 JSON 파싱을 직접 구현해야 함

using json = nlohmann::json;

int main() {
    std::string line;
    
    // READY
    std::getline(std::cin, line);
    json ready = {{"type", "READY"}, {"name", "MyAgent"}, {"version", "1.0"}};
    std::cout << ready.dump() << std::endl;
    
    // GAME_START
    std::getline(std::cin, line);
    json game_start = json::parse(line);
    int player_id = game_start["player_id"];
    
    // 게임 루프
    while (std::getline(std::cin, line)) {
        json msg = json::parse(line);
        
        if (msg["type"] == "VIEW") {
            json action = {{"type", "ACTION"}, {"action", "MOVE_UP"}};
            std::cout << action.dump() << std::endl;
        }
        else if (msg["type"] == "RESULT" || msg["type"] == "END") {
            break;
        }
    }
    
    return 0;
}
```

## 디버깅 팁
- STDERR에 디버그 메시지 출력 가능 (엔진에서는 무시됨)
- 로컬에서 먼저 테스트 후 제출 권장
- 리플레이 파일을 다운로드하여 게임 진행 확인 가능

## TODO
- [ ] 샘플 에이전트 코드 제공
- [ ] 로컬 테스트 도구 제공

