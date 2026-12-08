from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import db_helper
from lib.error import build_responses
from routers.schedule.status import (
    GROUP_NOT_FOUND,
    INVALID_SCHEDULE,
    SCHEDULE_NOT_READY,
    TEACHER_NOT_FOUND,
    UPSTREAM_UNAVAILABLE,
)

from . import crud
from .schemas import DeadlineParse, DeadlineParsed
from .status import (
    AI_NOT_CONFIGURED,
    AI_UNAVAILABLE,
    DATE_OR_TASK_REQUIRED,
    INVALID_AI_RESPONSE,
    SUBJECT_NOT_FOUND,
    SUBJECT_REQUIRED,
)

router = APIRouter(tags=["Deadline"])


@router.post(
    "/parse/",
    responses=build_responses(
        SUBJECT_REQUIRED,
        SUBJECT_NOT_FOUND,
        DATE_OR_TASK_REQUIRED,
        GROUP_NOT_FOUND,
        TEACHER_NOT_FOUND,
        SCHEDULE_NOT_READY,
        AI_NOT_CONFIGURED,
        AI_UNAVAILABLE,
        INVALID_AI_RESPONSE,
        UPSTREAM_UNAVAILABLE,
        INVALID_SCHEDULE,
    ),
)
async def deadline_parse(
    body: DeadlineParse,
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> DeadlineParsed:
    return await crud.parse_deadline(db, body.group, body.text)
