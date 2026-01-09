"""
PostgreSQL database connection management
"""
import psycopg2
import psycopg2.extras
import os
from contextlib import contextmanager
from typing import Optional
from app.settings import settings


class PostgreSQLDatabase:
    """PostgreSQL 데이터베이스 연결 관리"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self._init_db()
    
    def _init_db(self):
        """데이터베이스 초기화 (스키마 생성)"""
        schema_path = os.path.join(os.path.dirname(__file__), 'schema_postgresql.sql')
        
        if os.path.exists(schema_path):
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema = f.read()
            
            conn = psycopg2.connect(self.connection_string)
            try:
                cursor = conn.cursor()
                cursor.execute(schema)
                conn.commit()
            finally:
                conn.close()
    
    @contextmanager
    def get_connection(self):
        """
        데이터베이스 연결 컨텍스트 매니저
        
        Usage:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users")
        """
        conn = psycopg2.connect(
            self.connection_string,
            cursor_factory=psycopg2.extras.RealDictCursor
        )
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def execute(self, query: str, params: tuple = ()):
        """
        단일 쿼리 실행
        
        Returns:
            lastrowid (INSERT의 경우) 또는 None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            # PostgreSQL에서는 RETURNING id를 사용하거나 lastrowid 조회
            if query.strip().upper().startswith('INSERT'):
                try:
                    # RETURNING이 있는 경우
                    row = cursor.fetchone()
                    if row and 'id' in row:
                        return row['id']
                except:
                    pass
            
            return cursor.rowcount
    
    def fetchone(self, query: str, params: tuple = ()) -> Optional[dict]:
        """
        단일 행 조회
        
        Returns:
            dict 또는 None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def fetchall(self, query: str, params: tuple = ()) -> list:
        """
        여러 행 조회
        
        Returns:
            list of dict
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

