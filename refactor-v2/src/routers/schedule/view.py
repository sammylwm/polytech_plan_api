import re
from typing import Annotated

from fastapi import APIRouter, Query

from lib.error import build_responses
from routers.schedule.schemas import ScheduleRequest, ScheduleResponse

from . import crud
from .status import *

router = APIRouter(tags=["Schedule"])

GROUP_NUMBER = re.compile(r"[0-9]{3}-[0-9]{3,}")
GROUP_ID = re.compile(r"[0-9]+")


@router.get(
    "/",
    responses=build_responses(
        END_AFTER_START,
        LESSON_REQUIRES_DATE,
        GROUP_NOT_FOUND,
        TEACHER_NOT_FOUND,
        SCHEDULE_NOT_READY,
        UPSTREAM_UNAVAILABLE,
        INVALID_SCHEDULE,
    ),
)
async def get_schedule(
    filters: Annotated[ScheduleRequest, Query()],
) -> ScheduleResponse:
    if GROUP_ID.fullmatch(filters.group):
        return await crud.get_schedule_teacher(
            filters.group, filters.start, filters.end
        )
    if filters.session:
        return await crud.get_schedule_session(
            filters.group, filters.start, filters.end
        )
    return await crud.get_schedule_student(filters.group, filters.start, filters.end)
