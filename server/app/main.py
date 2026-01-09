"""
Server - 운영 포털 백엔드
FastAPI 엔트리포인트 (MVP - JSON 파일 기반)
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import health, auth, submissions, jobs, games
import os

# FastAPI 앱 초기화
app = FastAPI(
    title="AI Game Contest - Server (MVP)",
    description="운영 포털 백엔드 API",
    version="1.0.0-mvp",
)

# CORS 설정 (개발용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 데이터 디렉토리 생성
os.makedirs("./data/_db", exist_ok=True)
os.makedirs("./data/submissions", exist_ok=True)
os.makedirs("./data/replays", exist_ok=True)

# 라우터 등록
app.include_router(health.router)
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(submissions.router, prefix="/api/submissions", tags=["submissions"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])
app.include_router(games.router, prefix="/api", tags=["games"])

@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "AI Game Contest - Server API (MVP)",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )

