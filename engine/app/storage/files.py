"""
파일 저장/조회 유틸리티
"""
import os
import shutil
from typing import Optional


class FileStorage:
    """파일 저장소"""
    
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
    
    def save(self, filename: str, content: bytes) -> str:
        """
        파일 저장
        
        Returns:
            저장된 파일 경로
        """
        filepath = os.path.join(self.base_dir, filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'wb') as f:
            f.write(content)
        
        return filepath
    
    def read(self, filename: str) -> Optional[bytes]:
        """파일 읽기"""
        filepath = os.path.join(self.base_dir, filename)
        
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'rb') as f:
            return f.read()
    
    def exists(self, filename: str) -> bool:
        """파일 존재 여부"""
        filepath = os.path.join(self.base_dir, filename)
        return os.path.exists(filepath)
    
    def delete(self, filename: str) -> bool:
        """파일 삭제"""
        filepath = os.path.join(self.base_dir, filename)
        
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        
        return False
    
    def copy_to_workdir(self, filename: str, workdir: str) -> str:
        """
        파일을 작업 디렉토리로 복사
        
        Returns:
            복사된 파일 경로
        """
        src = os.path.join(self.base_dir, filename)
        dest = os.path.join(workdir, os.path.basename(filename))
        
        os.makedirs(workdir, exist_ok=True)
        shutil.copy(src, dest)
        
        return dest

