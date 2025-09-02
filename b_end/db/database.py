""""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# 임시로 SQLite 사용, 필요시 MySQL/PostgreSQL로 변경 가능
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    # SQLite 사용 시 필요한 옵션
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False} 
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# 프로젝트 루트 절대경로 계산 (현재 파일 기준 3단계 위)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))

# 절대경로로 test.db 위치 지정
SQLALCHEMY_DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'test.db')}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
