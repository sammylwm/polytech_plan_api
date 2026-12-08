import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

from lib.patterns import ATTACHMENT_PATTERN, GROUP_PATTERN

from .status import END_AFTER_START

Attachment = Annotated[str, Field(pattern=ATTACHMENT_PATTERN, max_length=512)]


class DeadlineRequest(BaseModel):
    group: str = Field(pattern=GROUP_PATTERN)
    start: datetime.date
    end: datetime.date

    @model_validator(mode="after")
    def check_dates(self) -> "DeadlineRequest":
        if self.end < self.start:
            raise END_AFTER_START
        return self


class DeadlineParse(BaseModel):
    group: str = Field(pattern=GROUP_PATTERN)
    text: str = Field(min_length=1, max_length=2000)


class DeadlineParsed(BaseModel):
    subject: str
    date: datetime.date
    homework: str


class DeadlineCreate(DeadlineParsed):
    group: str = Field(pattern=GROUP_PATTERN)
    subject: str = Field(min_length=1, max_length=255)
    homework: str = Field(min_length=1, max_length=2000)
    attachments: list[Attachment] = Field(default_factory=list, max_length=10)


class DeadlineRead(DeadlineParsed):
    id: int
    group: str
    attachments: list[str] = Field(default_factory=list)


class AIDeadline(BaseModel):
    model_config = ConfigDict(extra="ignore")

    subject: int | None = None
    date: datetime.date | None = None
    homework: str = ""
