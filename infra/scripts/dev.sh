#!/bin/bash
# 로컬 개발용 스크립트

echo "Starting AI Game Contest Platform (Development Mode)"
echo "===================================================="

# 색상 정의
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 서버 시작
echo -e "${BLUE}[1/3]${NC} Starting Server..."
cd ../server
pip install -r requirements.txt > /dev/null 2>&1
uvicorn app.main:app --reload --port 8000 &
SERVER_PID=$!
echo -e "${GREEN}✓${NC} Server started (PID: $SERVER_PID)"

# Engine 시작
echo -e "${BLUE}[2/3]${NC} Starting Engine..."
cd ../engine
pip install -r requirements.txt > /dev/null 2>&1
uvicorn app.main:app --reload --port 8001 &
ENGINE_PID=$!
echo -e "${GREEN}✓${NC} Engine started (PID: $ENGINE_PID)"

# Frontend 시작
echo -e "${BLUE}[3/3]${NC} Starting Frontend..."
cd ../frontend
npm install > /dev/null 2>&1
npm run dev &
FRONTEND_PID=$!
echo -e "${GREEN}✓${NC} Frontend started (PID: $FRONTEND_PID)"

echo ""
echo "===================================================="
echo -e "${GREEN}All services started!${NC}"
echo ""
echo "Services:"
echo "  - Server:   http://localhost:8000"
echo "  - Engine:   http://localhost:8001"
echo "  - Frontend: http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop all services"
echo "===================================================="

# 종료 시그널 핸들링
trap "kill $SERVER_PID $ENGINE_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM

# 대기
wait

