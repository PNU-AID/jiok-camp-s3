"""
C++ 빌드 (스텁)
"""
import os
import subprocess
from typing import Tuple
from app.settings import settings


def compile_cpp(code_path: str, workdir: str) -> Tuple[bool, str]:
    """
    C++ 컴파일
    
    Args:
        code_path: main.cpp 파일 경로
        workdir: 작업 디렉토리
    
    Returns:
        (성공 여부, 실행 파일 경로 또는 에러 메시지)
    """
    try:
        # 작업 디렉토리에 복사
        import shutil
        os.makedirs(workdir, exist_ok=True)
        
        source_path = os.path.join(workdir, "main.cpp")
        shutil.copy(code_path, source_path)
        
        # 컴파일
        output_path = os.path.join(workdir, "agent")
        
        cmd = [
            settings.cpp_compiler,
            *settings.cpp_flags.split(),
            source_path,
            "-o", output_path
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=settings.compile_timeout
        )
        
        if result.returncode != 0:
            return False, f"Compilation failed: {result.stderr}"
        
        return True, output_path
    
    except subprocess.TimeoutExpired:
        return False, "Compilation timeout"
    except Exception as e:
        return False, f"Compilation error: {str(e)}"

