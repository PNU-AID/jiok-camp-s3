"""
Engine Worker Loop
주기적으로 server에서 job을 가져와서 실제 게임 실행
"""
import time
import json
import os
import requests
from datetime import datetime
from app.game.engine_core import run_game

SERVER = "http://127.0.0.1:8000"
ENGINE_TOKEN = "dev-engine-token"
HEADERS = {"x-engine-token": ENGINE_TOKEN}
WORKDIR = "./data"

os.makedirs(WORKDIR, exist_ok=True)
os.makedirs(os.path.join(WORKDIR, "workdir"), exist_ok=True)

def get_submission_file(submission_id: int) -> str:
    """
    TODO: Server API에서 제출 파일 경로를 받아와야 함
    현재는 server/data/submissions/team_X/sub_Y/main.py 형태로 저장됨
    
    임시 방안: 샘플 AI 사용 또는 직접 경로 추론
    """
    # 샘플 AI 경로 (로컬 테스트용)
    # return os.path.join("app", "sample_ai", "goal_seeker.py")
    
    # 실제 제출 파일 경로 추론 (TODO: server에서 제공받아야 함)
    # 임시로 ../server/data/submissions 경로 사용
    server_data = os.path.abspath(os.path.join("..", "server", "data", "submissions"))
    
    # submissions.json에서 제출 정보 가져오기
    try:
        response = requests.get(
            f"{SERVER}/api/submissions/{submission_id}",
            headers=HEADERS,
            timeout=5
        )
        if response.status_code == 200:
            submission = response.json()
            # TODO: server가 file_path를 제공하도록 수정 필요
            # 현재는 추론
            team_id = submission.get("team_id", 1)
            filename = submission.get("filename", "main.py")
            path = os.path.join(server_data, f"team_{team_id}", f"sub_{submission_id}", filename)
            if os.path.exists(path):
                return path
    except:
        pass
    
    # 기본값: 샘플 AI
    print(f"[WARNING] Could not find submission {submission_id}, using sample AI")
    return os.path.join("app", "sample_ai", "goal_seeker.py")

def claim_job():
    """Job 가져오기"""
    try:
        response = requests.post(f"{SERVER}/api/jobs/claim", headers=HEADERS, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get("job")
        return None
    except Exception as e:
        print(f"[ERROR] Failed to claim job: {e}")
        return None

def complete_job(job_id: int, winner: str, reason: str, turns: int, replay_path: str):
    """Job 완료 보고"""
    try:
        with open(replay_path, 'rb') as f:
            files = {'replay': (f'game_{job_id}.jsonl', f, 'application/jsonl')}
            data = {
                'result': winner,  # 'A', 'B', 'DRAW'
                'turns': str(turns)
            }
            
            response = requests.post(
                f"{SERVER}/api/jobs/{job_id}/complete",
                headers=HEADERS,
                data=data,
                files=files,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"[SUCCESS] Job {job_id} completed: {winner} ({reason}) in {turns} turns")
                return True
            else:
                print(f"[ERROR] Failed to complete job {job_id}: {response.status_code}")
                return False
    except Exception as e:
        print(f"[ERROR] Failed to complete job {job_id}: {e}")
        return False

def process_job(job):
    """Job 처리"""
    job_id = job["id"]
    job_type = job.get("type", "baseline_eval")
    submission_id = job.get("submission_id")
    seed = job.get("seed", 12345)
    
    print(f"[PROCESSING] Job {job_id} - Type: {job_type}, Submission: {submission_id}, Seed: {seed}")
    
    # 제출 파일 가져오기
    try:
        ai_path_a = get_submission_file(submission_id)
        
        # 베이스라인은 샘플 AI 사용
        ai_path_b = os.path.join("app", "sample_ai", "random_walk.py")
        
        print(f"[GAME] Player A: {ai_path_a}")
        print(f"[GAME] Player B: {ai_path_b}")
        
        # 게임 실행
        result = run_game(job, ai_path_a, ai_path_b, WORKDIR)
        
        print(f"[RESULT] Winner: {result['winner']}, Reason: {result['reason']}, Turns: {result['turns']}")
        print(f"[REPLAY] {result['replay_path']}")
        
        # 결과 업로드
        complete_job(
            job_id,
            winner=result['winner'],
            reason=result['reason'],
            turns=result['turns'],
            replay_path=result['replay_path']
        )
        
    except Exception as e:
        print(f"[ERROR] Failed to process job {job_id}: {e}")
        import traceback
        traceback.print_exc()

def main():
    """워커 메인 루프"""
    print("=" * 60)
    print("Engine Worker Started")
    print(f"Server: {SERVER}")
    print("Waiting for jobs...")
    print("=" * 60)
    
    while True:
        try:
            # Job claim
            job = claim_job()
            
            if job:
                print(f"\n[CLAIMED] Job ID: {job['id']}")
                process_job(job)
            
            # 1초 대기
            time.sleep(1)
            
        except KeyboardInterrupt:
            print("\n[STOPPED] Worker stopped by user")
            break
        except Exception as e:
            print(f"[ERROR] Worker error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
