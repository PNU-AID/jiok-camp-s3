"""
JSON 파일 기반 임시 데이터베이스
MVP용 - 프로덕션에서는 PostgreSQL 사용
"""
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import threading

class JsonDB:
    """JSON 파일 기반 데이터 저장소"""
    
    def __init__(self, base_dir: str = "./data/_db"):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
        self.lock = threading.Lock()
        
        # 초기 데이터 구조
        self.files = {
            "teams.json": [],
            "users.json": [],
            "sessions.json": [],
            "submissions.json": [],
            "jobs.json": [],
            "games.json": []
        }
        
        # 파일이 없으면 초기화
        for filename in self.files.keys():
            filepath = os.path.join(base_dir, filename)
            if not os.path.exists(filepath):
                self._write_file(filename, self.files[filename])
    
    def _get_filepath(self, filename: str) -> str:
        return os.path.join(self.base_dir, filename)
    
    def _read_file(self, filename: str) -> List[Dict]:
        filepath = self._get_filepath(filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _write_file(self, filename: str, data: List[Dict]):
        filepath = self._get_filepath(filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def insert(self, filename: str, item: Dict) -> Dict:
        """항목 삽입 (id 자동 생성)"""
        with self.lock:
            data = self._read_file(filename)
            
            # id 생성
            if 'id' not in item:
                max_id = max([x.get('id', 0) for x in data], default=0)
                item['id'] = max_id + 1
            
            # created_at 자동 추가
            if 'created_at' not in item:
                item['created_at'] = datetime.utcnow().isoformat()
            
            data.append(item)
            self._write_file(filename, data)
            return item
    
    def find_all(self, filename: str) -> List[Dict]:
        """모든 항목 조회"""
        return self._read_file(filename)
    
    def find_one(self, filename: str, **filters) -> Optional[Dict]:
        """조건에 맞는 첫 항목 조회"""
        data = self._read_file(filename)
        for item in data:
            match = all(item.get(k) == v for k, v in filters.items())
            if match:
                return item
        return None
    
    def find_many(self, filename: str, **filters) -> List[Dict]:
        """조건에 맞는 모든 항목 조회"""
        data = self._read_file(filename)
        result = []
        for item in data:
            match = all(item.get(k) == v for k, v in filters.items())
            if match:
                result.append(item)
        return result
    
    def update(self, filename: str, item_id: int, updates: Dict) -> Optional[Dict]:
        """항목 업데이트"""
        with self.lock:
            data = self._read_file(filename)
            for item in data:
                if item.get('id') == item_id:
                    item.update(updates)
                    item['updated_at'] = datetime.utcnow().isoformat()
                    self._write_file(filename, data)
                    return item
            return None
    
    def delete(self, filename: str, item_id: int) -> bool:
        """항목 삭제"""
        with self.lock:
            data = self._read_file(filename)
            original_len = len(data)
            data = [x for x in data if x.get('id') != item_id]
            if len(data) < original_len:
                self._write_file(filename, data)
                return True
            return False

# 전역 인스턴스
db = JsonDB()

# 초기 데이터 생성
def init_data():
    """초기 사용자 및 팀 생성"""
    # 팀 생성
    if not db.find_one("teams.json", id=1):
        db.insert("teams.json", {
            "id": 1,
            "name": "AdminTeam",
            "active_submission_id": None
        })
    
    # 관리자 생성 (비밀번호: admin - bcrypt 없이 평문)
    if not db.find_one("users.json", username="admin"):
        db.insert("users.json", {
            "id": 1,
            "username": "admin",
            "password": "admin",  # MVP용 평문
            "role": "ADMIN",
            "team_id": 1,
            "is_active": True
        })

init_data()

