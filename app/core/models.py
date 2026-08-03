"""로그인 사용자 + 사용자별 추적 목록 매핑.

UserTracking은 tracking_id가 어느 사용자 것인지만 안다 — 추적의 실제 데이터(보유 종목,
시세 히스토리 등)는 여전히 live_tracker.py가 관리하는 app/data/live_tracking/*.json에 있다.
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=_utcnow)

    trackings = relationship("UserTracking", back_populates="user", cascade="all, delete-orphan")


class UserTracking(Base):
    __tablename__ = "user_trackings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    tracking_id = Column(String, unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=_utcnow)

    user = relationship("User", back_populates="trackings")
