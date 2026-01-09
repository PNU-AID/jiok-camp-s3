"""
Subprocess 유틸리티
에이전트 프로세스 실행 및 통신
"""
import subprocess
import asyncio
import json
from typing import Optional, Tuple
from app.settings import settings


class AgentProcess:
    """에이전트 프로세스 래퍼"""
    
    def __init__(self, executable: str, is_python: bool = False):
        """
        Args:
            executable: 실행 파일 경로 (Python: main.py, C++: agent)
            is_python: Python 코드 여부
        """
        self.executable = executable
        self.is_python = is_python
        self.process: Optional[subprocess.Popen] = None
    
    async def start(self):
        """프로세스 시작"""
        if self.is_python:
            cmd = [settings.python_cmd, self.executable]
        else:
            cmd = [self.executable]
        
        self.process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
    
    async def send_message(self, msg: dict):
        """메시지 전송"""
        if not self.process or not self.process.stdin:
            raise RuntimeError("Process not started")
        
        line = json.dumps(msg) + "\n"
        self.process.stdin.write(line)
        self.process.stdin.flush()
    
    async def receive_message(self, timeout: float = 1.0) -> Optional[dict]:
        """
        메시지 수신 (타임아웃 있음)
        
        Returns:
            수신한 메시지 dict 또는 None (타임아웃/에러)
        """
        if not self.process or not self.process.stdout:
            raise RuntimeError("Process not started")
        
        try:
            # asyncio를 사용한 타임아웃 처리
            line = await asyncio.wait_for(
                asyncio.to_thread(self.process.stdout.readline),
                timeout=timeout
            )
            
            if not line:
                return None
            
            return json.loads(line.strip())
        
        except asyncio.TimeoutError:
            return None
        except json.JSONDecodeError:
            return None
        except Exception:
            return None
    
    def terminate(self):
        """프로세스 종료"""
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
    
    def is_alive(self) -> bool:
        """프로세스 실행 중 여부"""
        return self.process is not None and self.process.poll() is None

