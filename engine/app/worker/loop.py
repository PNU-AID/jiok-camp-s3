"""
Worker 루프 (스텁)
Server에서 job을 가져와서 처리
TODO: 실제 Job Queue 연동
"""
import asyncio
from typing import Optional


class WorkerLoop:
    """Job Queue worker"""
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url
        self.running = False
    
    async def fetch_job(self) -> Optional[dict]:
        """
        Server에서 job 가져오기 (스텁)
        TODO: 실제 HTTP 요청으로 job pull
        """
        # TODO: requests 또는 httpx로 API 호출
        # GET /api/jobs?status=pending
        # POST /api/jobs/{job_id}/claim
        return None
    
    async def process_job(self, job: dict):
        """
        Job 처리
        
        Args:
            job: 작업 정보 dict
        """
        # TODO: job 타입에 따라 처리
        # - match: 1v1 대결
        # - evaluation: 전체 평가
        
        # TODO: 제출 코드 다운로드
        # TODO: 빌드
        # TODO: 실행
        # TODO: 결과 업로드
        pass
    
    async def complete_job(self, job_id: str, result: dict):
        """
        Job 완료 보고 (스텁)
        TODO: 실제 HTTP 요청으로 결과 전송
        """
        # TODO: POST /api/jobs/{job_id}/complete
        pass
    
    async def run(self):
        """Worker 루프 실행"""
        self.running = True
        
        print("Worker loop starting...")
        
        while self.running:
            try:
                # Job 가져오기
                job = await self.fetch_job()
                
                if job:
                    print(f"Processing job: {job['id']}")
                    await self.process_job(job)
                    await self.complete_job(job['id'], {})
                else:
                    # Job이 없으면 대기
                    await asyncio.sleep(5)
            
            except Exception as e:
                print(f"Worker error: {e}")
                await asyncio.sleep(10)
    
    def stop(self):
        """Worker 중지"""
        self.running = False

