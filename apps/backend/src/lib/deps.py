from typing import Annotated

from fastapi import Depends, Query
from shared.status import USER_NOT_FOUND
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User, db_helper

SessionDep = Annotated[AsyncSession, Depends(db_helper.session_getter)]


async def get_user(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    tg_uid: int = Query(...),
) -> User:
    user = await session.scalar(select(User).where(User.tg_uid == tg_uid))
    if user is None:
        raise USER_NOT_FOUND
    return user


UserDep = Annotated[User, Depends(get_user)]
