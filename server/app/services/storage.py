"""
파일 저장/조회 서비스 (로컬) (스텁)
TODO: S3 또는 다른 클라우드 스토리지로 확장
"""
import os
import aiofiles
from typing import Optional


class StorageService:
    """파일 저장 서비스"""
    
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
    
    async def save_file(self, path: str, content: bytes) -> str:
        """파일 저장"""
        full_path = os.path.join(self.base_dir, path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        async with aiofiles.open(full_path, "wb") as f:
            await f.write(content)
        
        return full_path
    
    async def read_file(self, path: str) -> Optional[bytes]:
        """파일 읽기"""
        full_path = os.path.join(self.base_dir, path)
        
        if not os.path.exists(full_path):
            return None
        
        async with aiofiles.open(full_path, "rb") as f:
            return await f.read()
    
    def file_exists(self, path: str) -> bool:
        """파일 존재 여부 확인"""
        full_path = os.path.join(self.base_dir, path)
        return os.path.exists(full_path)
    
    def delete_file(self, path: str) -> bool:
        """파일 삭제"""
        full_path = os.path.join(self.base_dir, path)
        
        if os.path.exists(full_path):
            os.remove(full_path)
            return True
        
        return False

