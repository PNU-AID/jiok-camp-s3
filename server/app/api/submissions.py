"""
제출 관리 API
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from datetime import datetime
import os
import aiofiles
from app.settings import settings
from app.schemas.dto import SubmissionResponse, SubmissionListItem

router = APIRouter()


def validate_file(filename: str, content: bytes) -> None:
    """파일 검증"""
    # 확장자 검증
    ext = os.path.splitext(filename)[1].lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file extension. Allowed: {settings.allowed_extensions}"
        )
    
    # 파일 크기 검증
    if len(content) > settings.max_file_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {settings.max_file_size} bytes"
        )
    
    # 파일명 검증 (main.py 또는 main.cpp만 허용)
    if filename not in ["main.py", "main.cpp"]:
        raise HTTPException(
            status_code=400,
            detail="Filename must be 'main.py' or 'main.cpp'"
        )


@router.post("", response_model=SubmissionResponse)
async def submit_code(file: UploadFile = File(...)):
    """
    코드 제출 (단일 파일 업로드)
    main.py 또는 main.cpp만 허용
    """
    # 파일 읽기
    content = await file.read()
    
    # 검증
    validate_file(file.filename, content)
    
    # TODO: 실제로는 사용자 ID와 타임스탬프를 기반으로 고유 ID 생성
    submission_id = f"sub-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    
    # 파일 저장
    user_dir = os.path.join(settings.submissions_dir, "user1")  # TODO: 실제 user_id 사용
    os.makedirs(user_dir, exist_ok=True)
    
    file_path = os.path.join(user_dir, f"{submission_id}_{file.filename}")
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)
    
    # TODO: DB에 제출 정보 저장
    # TODO: Job Queue에 작업 추가 (engine으로 전달)
    
    return SubmissionResponse(
        id=submission_id,
        filename=file.filename,
        size=len(content),
        status="uploaded",
        created_at=datetime.utcnow().isoformat(),
        message="File uploaded successfully. Processing will start soon."
    )


@router.get("", response_model=List[SubmissionListItem])
async def get_submissions():
    """
    제출 기록 조회 (스텁)
    TODO: 실제 DB에서 사용자의 제출 기록 조회
    """
    return [
        SubmissionListItem(
            id="sub-001",
            filename="main.py",
            status="completed",
            language="python",
            created_at="2026-01-08T10:00:00Z",
            is_main=True,
            score=1250.5,
            rank=5
        ),
        SubmissionListItem(
            id="sub-002",
            filename="main.cpp",
            status="completed",
            language="cpp",
            created_at="2026-01-07T15:30:00Z",
            is_main=False,
            score=1180.0,
            rank=8
        ),
        SubmissionListItem(
            id="sub-003",
            filename="main.py",
            status="failed",
            language="python",
            created_at="2026-01-06T09:00:00Z",
            is_main=False,
            error="Compilation error"
        ),
    ]


@router.post("/{submission_id}/select-main")
async def select_main_submission(submission_id: str):
    """
    메인 제출 선택 (스텁)
    리더보드에는 메인으로 선택된 제출만 반영됨
    TODO: DB에서 is_main 플래그 업데이트
    """
    # TODO: 실제 DB 업데이트
    return {
        "success": True,
        "submission_id": submission_id,
        "message": "Main submission updated"
    }

