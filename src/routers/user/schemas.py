from datetime import time

from pydantic import BaseModel, ConfigDict, Field

from lib.patterns import GROUP_PATTERN


class UserRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    tg_uid: int
    group: str = Field(pattern=GROUP_PATTERN)
    fio: str


class UserResponse(UserRequest):
    id: int
    reminder_enabled: bool
    reminder_time: time
