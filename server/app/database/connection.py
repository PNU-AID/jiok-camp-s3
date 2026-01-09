"""
Database connection management
SQLite와 PostgreSQL 둘 다 지원
"""
import sqlite3
import os
from contextlib import contextmanager
from typing import Optional
from app.settings import settings


class SQLiteDatabase:
    """SQLite 데이터베이스 연결 관리"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else '.', exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """데이터베이스 초기화 (스키마 생성)"""
        schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        
        if os.path.exists(schema_path):
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema = f.read()
            
            conn = sqlite3.connect(self.db_path)
            try:
                conn.executescript(schema)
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
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Row 객체로 반환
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
            lastrowid (INSERT의 경우)
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.lastrowid
    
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


# DB 타입에 따라 적절한 클래스 선택
def get_database():
    """설정에 따라 적절한 DB 인스턴스 반환"""
    if settings.database_type == "postgresql":
        from app.database.connection_postgresql import PostgreSQLDatabase
        return PostgreSQLDatabase(settings.database_url)
    else:
        return SQLiteDatabase(settings.database_url)


# 전역 DB 인스턴스
db = get_database()

