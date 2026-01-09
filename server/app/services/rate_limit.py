"""
Rate Limiting 서비스 (스텁)
TODO: Redis를 사용한 실제 Rate Limiting 구현
"""
from datetime import datetime
from typing import Dict


class RateLimitService:
    """
    Rate Limiting 서비스 (메모리 기반 스텁)
    실제로는 Redis를 사용해야 함
    """
    
    def __init__(self):
        # user_id -> (count, last_reset)
        self._counts: Dict[str, tuple[int, datetime]] = {}
    
    def check_limit(self, user_id: str, limit: int) -> bool:
        """
        제한 확인
        
        Args:
            user_id: 사용자 ID
            limit: 일일 제한 횟수
        
        Returns:
            제한 내이면 True, 초과하면 False
        """
        now = datetime.utcnow()
        
        if user_id not in self._counts:
            self._counts[user_id] = (0, now)
        
        count, last_reset = self._counts[user_id]
        
        # 날짜가 바뀌었으면 리셋
        if now.date() != last_reset.date():
            count = 0
            last_reset = now
        
        if count >= limit:
            return False
        
        # 카운트 증가
        self._counts[user_id] = (count + 1, last_reset)
        return True
    
    def get_remaining(self, user_id: str, limit: int) -> int:
        """남은 횟수 조회"""
        if user_id not in self._counts:
            return limit
        
        count, last_reset = self._counts[user_id]
        now = datetime.utcnow()
        
        # 날짜가 바뀌었으면 전체 허용
        if now.date() != last_reset.date():
            return limit
        
        return max(0, limit - count)

