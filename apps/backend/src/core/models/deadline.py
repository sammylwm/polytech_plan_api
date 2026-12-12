import datetime

from sqlalchemy import ARRAY, Date, String
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base


class Deadline(Base):
    group: Mapped[str] = mapped_column(String(64))
    teacher_id: Mapped[str | None] = mapped_column(String(64))
    date: Mapped[datetime.date] = mapped_column(Date)
    subject: Mapped[str] = mapped_column(String(255))
    description: Mapped[str]
    attachments: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
