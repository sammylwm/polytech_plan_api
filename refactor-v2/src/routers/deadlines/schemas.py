import datetime

from pydantic import BaseModel, ConfigDict, Field

from lib.patterns import GROUP_PATTERN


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


class DeadlineRead(DeadlineParsed):
    id: int
    group: str


class AIDeadline(BaseModel):
    model_config = ConfigDict(extra="ignore")

    subject: int | None = None
    date: datetime.date | None = None
    homework: str = ""
