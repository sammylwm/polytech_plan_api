from datetime import datetime

from sqlalchemy import select

from core.models import User, db_helper


async def get_reminders():
    async with db_helper.session_factory() as session:
        now_minute = datetime.now().time().replace(second=0, microsecond=0)
        stmt = select(User.tg_uid).where(
            User.reminder_enabled == True, User.reminder_time == now_minute
        )
        users = (await session.scalars(stmt)).all()
        return users
