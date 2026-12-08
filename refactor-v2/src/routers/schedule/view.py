from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import db_helper
from lib.error import build_responses
from routers.schedule.schemas import ScheduleRequest, ScheduleResponse

from . import crud
from .status import *

router = APIRouter(tags=["Schedule"])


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
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> ScheduleResponse:
    return await crud.get_schedule(
        db, filters.group, filters.start, filters.end, filters.session
    )
