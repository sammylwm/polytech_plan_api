from collections.abc import Awaitable, Callable
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import ScheduleKind, WeekSchedule
from routers.schedule.schemas import Lesson, ScheduleResponse

from .client import fetch_group, fetch_teacher
from .parser import expand, parse_grid, parse_teacher

WEEK = timedelta(days=7)

Fetcher = Callable[[], Awaitable[list[Lesson]]]


async def get_schedule_student(
    db: AsyncSession, group: str, start: date, end: date
) -> ScheduleResponse:
    return await _cached(
        db, group, ScheduleKind.STUDENT, start, end, lambda: _fetch_group(group, False)
    )


async def get_schedule_session(
    db: AsyncSession, group: str, start: date, end: date
) -> ScheduleResponse:
    return await _cached(
        db, group, ScheduleKind.SESSION, start, end, lambda: _fetch_group(group, True)
    )


async def get_schedule_teacher(
    db: AsyncSession, teacher_id: str, start: date, end: date
) -> ScheduleResponse:
    return await _cached(
        db,
        teacher_id,
        ScheduleKind.TEACHER,
        start,
        end,
        lambda: _fetch_teacher(teacher_id),
    )


async def get_lessons(
    group: str, start: date, end: date, session: bool = False
) -> list[Lesson]:
    return expand(await _fetch_group(group, session), start, end)


async def _cached(
    db: AsyncSession,
    owner: str,
    kind: ScheduleKind,
    start: date,
    end: date,
    fetch: Fetcher,
) -> ScheduleResponse:
    weeks = _weeks(start, end)
    cached = await _load_weeks(db, owner, kind, weeks)
    if any(week not in cached for week in weeks):
        lessons = await fetch()
        for week in weeks:
            cached[week] = expand(lessons, week, week + WEEK - timedelta(days=1))
            await _save_week(db, owner, kind, week, cached[week])
        await db.commit()
    return ScheduleResponse(
        lessons=[
            lesson
            for week in weeks
            for lesson in cached[week]
            if lesson.date_lesson and start <= lesson.date_lesson <= end
        ]
    )


def _weeks(start: date, end: date) -> list[date]:
    week = start - timedelta(days=start.weekday())
    weeks = []
    while week <= end:
        weeks.append(week)
        week += WEEK
    return weeks


async def _load_weeks(
    db: AsyncSession, owner: str, kind: ScheduleKind, weeks: list[date]
) -> dict[date, list[Lesson]]:
    rows = await db.scalars(
        select(WeekSchedule).where(
            WeekSchedule.owner == owner,
            WeekSchedule.kind == kind,
            WeekSchedule.week_start.in_(weeks),
        )
    )
    return {
        row.week_start: [Lesson.model_validate(item) for item in row.lessons]
        for row in rows
    }


async def _save_week(
    db: AsyncSession,
    owner: str,
    kind: ScheduleKind,
    week: date,
    lessons: list[Lesson],
) -> None:
    payload = [lesson.model_dump(mode="json") for lesson in lessons]
    stmt = insert(WeekSchedule).values(
        owner=owner, kind=kind, week_start=week, lessons=payload
    )
    stmt = stmt.on_conflict_do_update(
        index_elements=[WeekSchedule.owner, WeekSchedule.kind, WeekSchedule.week_start],
        set_={"lessons": stmt.excluded.lessons, "updated_at": stmt.excluded.updated_at},
        where=WeekSchedule.lessons != stmt.excluded.lessons,
    )
    await db.execute(stmt)


async def _fetch_group(group: str, session: bool) -> list[Lesson]:
    return parse_grid(await fetch_group(group, session))


async def _fetch_teacher(teacher_id: str) -> list[Lesson]:
    return parse_teacher(await fetch_teacher(teacher_id))
