"""DB 연결 — 로그인 사용자와 "누구의 추적인지" 매핑을 저장한다.

로컬 개발은 SQLite(app/data/app.db), 배포는 RDS Postgres(DATABASE_URL 환경변수)를 쓴다.
추적 자체의 시세·보유 종목 데이터는 여전히 app/data/live_tracking/*.json 파일에 있다 —
DB는 계정 시스템을 위한 최소한의 레이어일 뿐, 기존 파일 기반 구조를 대체하지 않는다.
"""
import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

_DEFAULT_SQLITE_PATH = Path(__file__).resolve().parents[1] / "data" / "app.db"
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{_DEFAULT_SQLITE_PATH}")

_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db() -> None:
    from . import models  # noqa: F401 — import해야 모델이 Base.metadata에 등록된다
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
