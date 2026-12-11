import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

from lib.patterns import ATTACHMENT_PATTERN

from .status import END_AFTER_START

Attachment = Annotated[str, Field(pattern=ATTACHMENT_PATTERN, max_length=512)]


class DeadlineRequest(BaseModel):
    start: datetime.date = Field(default_factory=lambda: datetime.date.today())
    end: datetime.date = Field(default_factory=lambda: datetime.date.today())

    @model_validator(mode="after")
    def check_dates(self) -> "DeadlineRequest":
        if self.end < self.start:
            raise END_AFTER_START
        return self


class DeadlineParse(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class DeadlineParsed(BaseModel):
    subject: str
    date: datetime.date
    homework: str


class DeadlineCreate(DeadlineParsed):
    subject: str = Field(min_length=1, max_length=255)
    homework: str = Field(min_length=1, max_length=2000)
    attachments: list[Attachment] = Field(default_factory=list, max_length=10)


class DeadlineRead(DeadlineParsed):
    id: int
    attachments: list[str] = Field(default_factory=list)


class AIDeadline(BaseModel):
    model_config = ConfigDict(extra="ignore")

    subject: int | None = None
    date: datetime.date | None = None
    homework: str = ""
