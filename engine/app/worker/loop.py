"""
Engine Worker Loop (MVP)
주기적으로 server에서 job을 가져와서 처리
"""
import time
import json
import os
import requests
from datetime import datetime

SERVER = "http://127.0.0.1:8000"
ENGINE_TOKEN = "dev-engine-token"
HEADERS = {"x-engine-token": ENGINE_TOKEN}
WORKDIR = "./data/workdir"

os.makedirs(WORKDIR, exist_ok=True)

def generate_dummy_replay(game_id: int, turns: int = 10) -> str:
    """더미 리플레이 생성"""
    replay_path = os.path.join(WORKDIR, f"game_{game_id}.jsonl")
    
    events = []
    
    # GAME_INIT
    events.append({
        "event": "GAME_INIT",
        "timestamp": datetime.utcnow().isoformat(),
        "game_id": game_id,
        "seed": 12345,
        "players": [
            {"id": 1, "name": "PlayerA"},
            {"id": 2, "name": "Baseline"}
        ]
    })
    
    # 턴 이벤트
    for turn in range(1, turns + 1):
        events.append({
            "event": "TURN_START",
            "timestamp": datetime.utcnow().isoformat(),
            "turn": turn
        })
        
        events.append({
            "event": "ACTION",
            "timestamp": datetime.utcnow().isoformat(),
            "turn": turn,
            "player_id": 1,
            "action": "MOVE_UP"
        })
        
        events.append({
            "event": "STATE_UPDATE",
            "timestamp": datetime.utcnow().isoformat(),
            "turn": turn,
            "players": [
                {"id": 1, "hp": 100 - turn, "position": {"x": 5, "y": 5}},
                {"id": 2, "hp": 100 - turn, "position": {"x": 8, "y": 8}}
            ]
        })
        
        events.append({
            "event": "TURN_END",
            "timestamp": datetime.utcnow().isoformat(),
            "turn": turn
        })
    
    # GAME_END
    events.append({
        "event": "GAME_END",
        "timestamp": datetime.utcnow().isoformat(),
        "winner": 1,
        "result": "WIN",
        "total_turns": turns
    })
    
    # JSONL 파일 작성
    with open(replay_path, 'w', encoding='utf-8') as f:
        for event in events:
            f.write(json.dumps(event) + "\n")
    
    return replay_path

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

def complete_job(job_id: int, result: str, turns: int, replay_path: str):
    """Job 완료 보고"""
    try:
        with open(replay_path, 'rb') as f:
            files = {'replay': (f'game_{job_id}.jsonl', f, 'application/jsonl')}
            data = {'result': result, 'turns': str(turns)}
            
            response = requests.post(
                f"{SERVER}/api/jobs/{job_id}/complete",
                headers=HEADERS,
                data=data,
                files=files,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"[SUCCESS] Job {job_id} completed")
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
    print(f"[PROCESSING] Job {job_id} - Type: {job.get('type')}, Submission: {job.get('submission_id')}")
    
    # 더미 시뮬레이션 (10턴)
    replay_path = generate_dummy_replay(job_id, turns=10)
    print(f"[GENERATED] Replay: {replay_path}")
    
    # 결과 업로드
    complete_job(job_id, result="WIN", turns=10, replay_path=replay_path)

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
