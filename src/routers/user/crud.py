from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.user import User
from routers.user.schemas import UserRemindersRequest
from routers.user.status import *


async def patch_reminders(
    db: AsyncSession, tg_uid: int, user_model: UserRemindersRequest
) -> User:
    user = await db.scalar(select(User).where(User.tg_uid == tg_uid))
    if not user:
        raise USER_NOT_FOUND
    updates = user_model.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(user, key, value)
    await db.commit()
    await db.refresh(user)
    return user


async def get_user(db: AsyncSession, tg_uid: int) -> User:
    user = await db.scalar(select(User).where(User.tg_uid == tg_uid))
    if not user:
        raise USER_NOT_FOUND
    return user


async def get_all_users(db: AsyncSession) -> Sequence[User]:
    users = await db.scalars(select(User))
    return users.all()


async def create_user(
    db: AsyncSession,
    tg_uid: int,
    group: str,
    fio: str,
) -> User:
    user = User(
        tg_uid=tg_uid,
        group=group,
        fio=fio,
    )
    db.add(user)
    try:
        await db.commit()
        await db.refresh(user)
        return user
    except IntegrityError:
        await db.rollback()
        raise USER_ALREADY_EXISTS


async def delete_user(
    db: AsyncSession,
    tg_uid: int,
):
    user = await db.scalar(select(User).where(User.tg_uid == tg_uid))
    if not user:
        raise USER_NOT_FOUND
    await db.delete(user)
    await db.commit()
