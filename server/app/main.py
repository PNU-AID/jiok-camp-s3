"""
Server - 운영 포털 백엔드
FastAPI 엔트리포인트
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.settings import settings
from app.api import health, auth, me, submissions, jobs, results, leaderboard
import os


# FastAPI 앱 초기화
app = FastAPI(
    title="AI Game Contest - Server",
    description="운영 포털 백엔드 API",
    version="1.0.0",
)

# CORS 설정 (세션 쿠키 사용을 위해 credentials=True 필수)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,  # 정확한 origin 지정 (와일드카드 불가)
    allow_credentials=True,  # 쿠키 전송 허용
    allow_methods=["*"],
    allow_headers=["*"],
)

# 데이터 디렉토리 생성
os.makedirs(settings.submissions_dir, exist_ok=True)
os.makedirs(settings.replays_dir, exist_ok=True)

# 라우터 등록
app.include_router(health.router)
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(me.router, prefix="/api", tags=["me"])
app.include_router(submissions.router, prefix="/api/submissions", tags=["submissions"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])
app.include_router(results.router, prefix="/api/replays", tags=["replays"])
app.include_router(leaderboard.router, prefix="/api/leaderboard", tags=["leaderboard"])


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "AI Game Contest - Server API",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=True
    )

