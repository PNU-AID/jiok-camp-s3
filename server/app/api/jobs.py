"""
Job Queue API (스텁)
Engine 서버와 통신하기 위한 작업 큐 관리
TODO: Redis + Celery 또는 RabbitMQ 구현
"""
from fastapi import APIRouter, HTTPException
from typing import List
from app.schemas.dto import JobInfo

router = APIRouter()


@router.get("", response_model=List[JobInfo])
async def list_jobs():
    """
    작업 목록 조회 (스텁)
    TODO: 실제 Job Queue에서 조회
    """
    return [
        JobInfo(
            id="job-001",
            type="match",
            status="completed",
            submission_ids=["sub-001", "sub-002"],
            created_at="2026-01-08T10:00:00Z",
            completed_at="2026-01-08T10:05:00Z"
        ),
        JobInfo(
            id="job-002",
            type="match",
            status="running",
            submission_ids=["sub-001", "sub-003"],
            created_at="2026-01-08T11:00:00Z"
        ),
    ]


@router.post("/{job_id}/claim")
async def claim_job(job_id: str):
    """
    작업 할당 (Engine이 호출) (스텁)
    TODO: Job을 Engine에 할당하고 상태 업데이트
    """
    # TODO: 실제 Job Queue에서 작업 할당
    return {
        "success": True,
        "job_id": job_id,
        "message": "Job claimed"
    }


@router.post("/{job_id}/complete")
async def complete_job(job_id: str):
    """
    작업 완료 (Engine이 호출) (스텁)
    TODO: 작업 완료 처리 및 결과 저장
    """
    # TODO: 결과 저장 및 리더보드 업데이트
    return {
        "success": True,
        "job_id": job_id,
        "message": "Job completed"
    }

