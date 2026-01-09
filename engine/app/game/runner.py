"""
AI 프로세스 실행 및 STDIO 통신
"""
import subprocess
import os
import time
from typing import Optional, Tuple
import threading


class AIRunner:
    """AI 프로세스 관리자"""
    
    def __init__(self, ai_path: str, player_name: str, log_dir: str, job_id: int):
        """
        Args:
            ai_path: main.py 또는 main.cpp 경로
            player_name: "A" or "B"
            log_dir: stderr 로그 저장 경로
            job_id: job ID
        """
        self.ai_path = ai_path
        self.player_name = player_name
        self.log_dir = log_dir
        self.job_id = job_id
        
        os.makedirs(log_dir, exist_ok=True)
        
        self.process: Optional[subprocess.Popen] = None
        self.stderr_file = None
        self.is_alive = False
    
    def start(self) -> bool:
        """프로세스 시작"""
        try:
            # stderr 로그 파일
            stderr_path = os.path.join(self.log_dir, f"job_{self.job_id}_{self.player_name}.err")
            self.stderr_file = open(stderr_path, 'w', encoding='utf-8')
            
            # Python/C++ 구분
            if self.ai_path.endswith('.py'):
                cmd = ['python', self.ai_path]
            elif self.ai_path.endswith('.cpp'):
                # C++는 컴파일 필요 (간단히 구현)
                exe_path = self.ai_path.replace('.cpp', '.exe')
                compile_result = subprocess.run(
                    ['g++', '-o', exe_path, self.ai_path],
                    capture_output=True,
                    timeout=10
                )
                if compile_result.returncode != 0:
                    print(f"[Runner] Compile failed: {self.player_name}")
                    self.stderr_file.write(f"Compile error:\n{compile_result.stderr.decode()}\n")
                    return False
                cmd = [exe_path]
            else:
                print(f"[Runner] Unknown file type: {self.ai_path}")
                return False
            
            # 프로세스 시작
            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=self.stderr_file,
                text=True,
                bufsize=1
            )
            
            self.is_alive = True
            print(f"[Runner] Started {self.player_name}: PID {self.process.pid}")
            return True
        
        except Exception as e:
            print(f"[Runner] Failed to start {self.player_name}: {e}")
            return False
    
    def write_line(self, line: str):
        """STDIN에 한 줄 쓰기"""
        if not self.is_alive or not self.process or not self.process.stdin:
            return
        
        try:
            self.process.stdin.write(line + '\n')
            self.process.stdin.flush()
        except Exception as e:
            print(f"[Runner] Write failed {self.player_name}: {e}")
            self.is_alive = False
    
    def read_line(self, timeout: float = 1.0) -> Tuple[Optional[str], bool]:
        """
        STDOUT에서 한 줄 읽기 (timeout 포함)
        Returns: (line, is_timeout)
        """
        if not self.is_alive or not self.process or not self.process.stdout:
            return None, False
        
        result = [None]
        timed_out = [False]
        
        def read_thread():
            try:
                line = self.process.stdout.readline()
                if line:
                    result[0] = line.strip()
                else:
                    # EOF
                    self.is_alive = False
            except Exception as e:
                print(f"[Runner] Read failed {self.player_name}: {e}")
                self.is_alive = False
        
        thread = threading.Thread(target=read_thread, daemon=True)
        thread.start()
        thread.join(timeout=timeout)
        
        if thread.is_alive():
            # Timeout
            timed_out[0] = True
            # 프로세스 강제 종료는 하지 않음 (다음 read에서 처리)
        
        return result[0], timed_out[0]
    
    def terminate(self):
        """프로세스 종료"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=2)
            except:
                self.process.kill()
        
        if self.stderr_file:
            self.stderr_file.close()
        
        self.is_alive = False
        print(f"[Runner] Terminated {self.player_name}")

