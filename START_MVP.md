# MVP 실행 가이드

## 🚀 빠른 시작

### Windows에서 실행

#### 1단계: Server 실행
```powershell
# 터미널 1
cd server
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

#### 2단계: Engine API 실행
```powershell
# 터미널 2 (새 PowerShell 창)
cd engine
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

#### 3단계: Engine Worker 실행
```powershell
# 터미널 3 (새 PowerShell 창)
cd engine
python -m app.worker.loop
```

#### 4단계: Frontend 실행
```powershell
# 터미널 4 (새 PowerShell 창)
cd frontend
npm install
npm run dev
```

### Linux/Mac에서 실행

#### 1단계: Server 실행
```bash
# 터미널 1
cd server
pip3 install -r requirements.txt
python3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

#### 2단계: Engine API 실행
```bash
# 터미널 2
cd engine
pip3 install -r requirements.txt
python3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

#### 3단계: Engine Worker 실행
```bash
# 터미널 3
cd engine
python3 -m app.worker.loop
```

#### 4단계: Frontend 실행
```bash
# 터미널 4
cd frontend
npm install
npm run dev
```

## 📍 접속 주소

- **Frontend**: http://127.0.0.1:5173
- **Server API**: http://127.0.0.1:8000
- **Server API Docs**: http://127.0.0.1:8000/docs
- **Engine API**: http://127.0.0.1:8001

## 🔐 로그인 정보

- **Username**: `admin`
- **Password**: `admin`

## 📝 사용 시나리오

1. 브라우저에서 http://127.0.0.1:5173 접속
2. `admin` / `admin`으로 로그인
3. "제출" 메뉴 클릭
4. Python 선택 후 `main.py` 파일 업로드 (또는 C++ → `main.cpp`)
5. Engine Worker 터미널에서 처리 로그 확인
6. "대시보드" 메뉴에서 게임 결과 확인
7. "리플레이 보기" 클릭하여 replay.jsonl 확인

## 🧪 테스트용 샘플 파일

### main.py
```python
# 샘플 Python 에이전트
import sys
import json

def main():
    for line in sys.stdin:
        data = json.loads(line)
        if data.get("type") == "VIEW":
            response = {"type": "ACTION", "action": "MOVE_UP"}
            print(json.dumps(response))
            sys.stdout.flush()

if __name__ == "__main__":
    main()
```

### main.cpp
```cpp
// 샘플 C++ 에이전트
#include <iostream>
#include <string>

int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        std::cout << "{\"type\":\"ACTION\",\"action\":\"MOVE_UP\"}" << std::endl;
    }
    return 0;
}
```

## ❗ 트러블슈팅

### Python 버전 확인
```bash
python --version
# Python 3.11 이상 권장
```

### 포트 충돌
이미 포트가 사용 중이면:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### CORS 에러
- 반드시 http://127.0.0.1:5173 에서 접속
- localhost:5173 은 CORS 에러 발생 가능

### Worker가 Job을 처리하지 않음
- Server가 먼저 실행되었는지 확인
- Engine Worker 터미널에 에러가 없는지 확인

## 🛑 전체 중지

모든 터미널에서 `Ctrl + C` 누르기

## 📂 생성되는 데이터

```
server/data/
├─ _db/           # JSON 파일 DB
├─ submissions/   # 제출 파일
└─ replays/       # 리플레이 파일

engine/data/
└─ workdir/       # 임시 작업 파일
```

데이터 초기화:
```bash
# Windows
rmdir /s /q server\data
rmdir /s /q engine\data

# Linux/Mac
rm -rf server/data engine/data
```

