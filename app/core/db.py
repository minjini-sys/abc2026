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
# 요청은 스레드풀(기본 40개)에서 처리되는데 SQLAlchemy 기본 풀은 연결 15개(5+10)까지만 내준다.
# 동시 요청이 그보다 많으면 나머지는 연결을 30초 기다리다 500으로 끝난다(2026-12-27 부하 실험에서 확인).
# 풀 크기를 스레드 수에 맞춰 기다리는 일이 없게 한다.
_pool_size = int(os.environ.get("DB_POOL_SIZE", "40"))
engine = create_engine(DATABASE_URL, connect_args=_connect_args, pool_size=_pool_size, max_overflow=0)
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
