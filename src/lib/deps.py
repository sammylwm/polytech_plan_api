from typing import Annotated

from fastapi import Depends, HTTPException, Query, status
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
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        )
    return user


UserDep = Annotated[User, Depends(get_user)]
