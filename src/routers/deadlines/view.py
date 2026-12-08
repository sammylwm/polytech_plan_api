from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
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
from .schemas import (
    DeadlineCreate,
    DeadlineParse,
    DeadlineParsed,
    DeadlineRead,
    DeadlineRequest,
)
from .status import (
    AI_NOT_CONFIGURED,
    AI_UNAVAILABLE,
    DATE_OR_TASK_REQUIRED,
    DEADLINE_NOT_FOUND,
    END_AFTER_START,
    INVALID_AI_RESPONSE,
    SUBJECT_NOT_FOUND,
    SUBJECT_REQUIRED,
)

router = APIRouter(tags=["Deadline"])


@router.get("/", responses=build_responses(END_AFTER_START))
async def deadline_list(
    filters: Annotated[DeadlineRequest, Query()],
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> list[DeadlineRead]:
    return await crud.list_deadlines(db, filters.group, filters.start, filters.end)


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


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    responses=build_responses(
        SUBJECT_NOT_FOUND,
        GROUP_NOT_FOUND,
        TEACHER_NOT_FOUND,
        SCHEDULE_NOT_READY,
        UPSTREAM_UNAVAILABLE,
        INVALID_SCHEDULE,
    ),
)
async def deadline_create(
    body: DeadlineCreate,
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> DeadlineRead:
    return await crud.create_deadline(db, body)


@router.delete(
    "/{deadline_id}/",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=build_responses(DEADLINE_NOT_FOUND),
)
async def deadline_delete(
    deadline_id: int,
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> None:
    await crud.delete_deadline(db, deadline_id)
