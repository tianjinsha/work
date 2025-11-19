from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'xinjianji.db')
engine = create_engine(f'sqlite:///{DB_PATH}', future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

class Base(DeclarativeBase):
    pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE_DIR = os.path.join(BASE_DIR, 'storage')
os.makedirs(STORAGE_DIR, exist_ok=True)


REPORTS_DIR = os.path.join(STORAGE_DIR, "reports")

# 第三方API配置（需要根据实际情况配置）
THIRD_PARTY_API_URL = os.getenv("THIRD_PARTY_API_URL", "https://api.credit-service.com/v1")
THIRD_PARTY_API_KEY = os.getenv("THIRD_PARTY_API_KEY", "your-api-key-here")
