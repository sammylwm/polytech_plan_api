from datetime import time

from sqlalchemy import Boolean, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class User(Base):
    tg_uid: Mapped[int] = mapped_column(Integer, unique=True)
    group: Mapped[str] = mapped_column(String(64))
    reminder_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    reminder_time: Mapped[time] = mapped_column(Time, default=time(8, 0))
    fio: Mapped[str] = mapped_column(String)
