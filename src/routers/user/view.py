from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import db_helper
from lib.error import build_responses
from routers.user.schemas import UserRequest, UserResponse
from routers.user.status import *

from . import crud

router = APIRouter(tags=["User"])


@router.get("/")
async def get_all_users(
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> Sequence[UserResponse]:
    return await crud.get_all_users(db=db)


@router.post("/", responses=build_responses(USER_ALREADY_EXISTS))
async def create_user(
    body: UserRequest,
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> UserResponse:
    return await crud.create_user(
        db=db, tg_uid=body.tg_uid, group=body.group, fio=body.fio
    )


@router.delete(
    "/{tg_uid}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=build_responses(USER_NOT_FOUND),
)
async def delete_user(
    tg_uid: int,
    db: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    await crud.delete_user(db=db, tg_uid=tg_uid)
