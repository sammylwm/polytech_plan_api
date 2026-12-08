import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import Date, DateTime, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base


class ScheduleKind(StrEnum):
    STUDENT = "student"
    SESSION = "session"
    TEACHER = "teacher"


class WeekSchedule(Base):
    __tablename__ = "week_schedules"
    __table_args__ = (UniqueConstraint("owner", "kind", "week_start"),)

    owner: Mapped[str] = mapped_column(String(64), index=True)
    kind: Mapped[ScheduleKind] = mapped_column(String(16))
    week_start: Mapped[datetime.date] = mapped_column(Date)
    lessons: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class OwnerSubjects(Base):
    __tablename__ = "owner_subjects"

    owner: Mapped[str] = mapped_column(String(64), unique=True)
    subjects: Mapped[dict[str, list[str]]] = mapped_column(JSONB, default=dict)
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
