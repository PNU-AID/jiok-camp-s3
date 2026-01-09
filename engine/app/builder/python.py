"""
Python 빌드/검증 (스텁)
"""
import os
import ast
from typing import Tuple


def validate_python(code_path: str) -> Tuple[bool, str]:
    """
    Python 코드 검증
    
    Args:
        code_path: main.py 파일 경로
    
    Returns:
        (성공 여부, 에러 메시지)
    """
    try:
        with open(code_path, 'r', encoding='utf-8') as f:
            code = f.read()
        
        # 문법 체크
        ast.parse(code)
        
        # TODO: 추가 검증
        # - 금지된 import 확인 (os.system, subprocess 등)
        # - 파일 I/O 체크
        # - 네트워크 체크
        
        return True, ""
    
    except SyntaxError as e:
        return False, f"Syntax error: {str(e)}"
    except Exception as e:
        return False, f"Validation error: {str(e)}"


def prepare_python(code_path: str, workdir: str) -> Tuple[bool, str]:
    """
    Python 실행 준비
    
    Args:
        code_path: main.py 원본 경로
        workdir: 작업 디렉토리
    
    Returns:
        (성공 여부, 준비된 실행 경로 또는 에러 메시지)
    """
    # 검증
    success, error = validate_python(code_path)
    if not success:
        return False, error
    
    # 작업 디렉토리에 복사
    import shutil
    os.makedirs(workdir, exist_ok=True)
    
    dest_path = os.path.join(workdir, "main.py")
    shutil.copy(code_path, dest_path)
    
    return True, dest_path

