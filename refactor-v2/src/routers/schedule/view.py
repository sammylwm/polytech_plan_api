import re
from typing import Annotated

from fastapi import APIRouter, Query

from routers.schedule.schemas import ScheduleRequest, ScheduleResponse

from . import crud

router = APIRouter(tags=["Schedule"])

GROUP_NUMBER = re.compile(r"[0-9]{3}-[0-9]{3,}")
GROUP_ID = re.compile(r"[0-9]+")


@router.get("/")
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
