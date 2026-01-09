"""
Engine - 시뮬레이션/채점 서버
FastAPI 엔트리포인트
"""
from fastapi import FastAPI
from app.settings import settings
from app.api import health
import os


# FastAPI 앱 초기화
app = FastAPI(
    title="AI Game Contest - Engine",
    description="시뮬레이션/채점 서버",
    version="1.0.0",
)

# 데이터 디렉토리 생성
os.makedirs(settings.workdir, exist_ok=True)
os.makedirs(settings.replay_dir, exist_ok=True)

# 라우터 등록
app.include_router(health.router)


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "AI Game Contest - Engine",
        "docs": "/docs",
        "health": "/health"
    }


@app.on_event("startup")
async def startup_event():
    """서버 시작 시 실행"""
    print("Engine server starting...")
    # TODO: Worker 시작 (별도 스레드 또는 프로세스)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=True
    )

