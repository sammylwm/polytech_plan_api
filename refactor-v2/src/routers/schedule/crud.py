from collections.abc import Awaitable, Callable
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import GroupSubjects, ScheduleKind, WeekSchedule
from lib.error import AppHTTPException
from routers.schedule.schemas import Lesson, ScheduleResponse

from .client import fetch_group, fetch_teacher
from .parser import expand, parse_grid, parse_teacher
from .status import GROUP_NOT_FOUND, SCHEDULE_NOT_READY

WEEK = timedelta(days=7)
SUBJECTS_TTL = timedelta(days=1)
SUBJECT_KINDS = (ScheduleKind.STUDENT, ScheduleKind.SESSION)
OPTIONAL_ERRORS = (SCHEDULE_NOT_READY, GROUP_NOT_FOUND)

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
        if kind in SUBJECT_KINDS:
            await _save_subjects(db, owner, kind, lessons)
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


async def get_subjects(db: AsyncSession, group: str) -> list[str]:
    rows = await db.scalars(
        select(GroupSubjects).where(
            GroupSubjects.group == group, GroupSubjects.kind.in_(SUBJECT_KINDS)
        )
    )
    found = {row.kind: row for row in rows}
    expired = datetime.now(UTC) - SUBJECTS_TTL
    result: set[str] = set()
    for kind in SUBJECT_KINDS:
        row = found.get(kind)
        if row is not None and row.updated_at > expired:
            result.update(row.subjects)
            continue
        result.update(await _refresh_subjects(db, group, kind))
    await db.commit()
    return sorted(result)


async def _refresh_subjects(
    db: AsyncSession, group: str, kind: ScheduleKind
) -> list[str]:
    try:
        lessons = await _fetch_group(group, kind == ScheduleKind.SESSION)
    except AppHTTPException as exc:
        if kind == ScheduleKind.STUDENT or exc not in OPTIONAL_ERRORS:
            raise
        lessons = []
    return await _save_subjects(db, group, kind, lessons)


async def _save_subjects(
    db: AsyncSession, group: str, kind: ScheduleKind, lessons: list[Lesson]
) -> list[str]:
    subjects = sorted({lesson.subject for lesson in lessons})
    stmt = insert(GroupSubjects).values(group=group, kind=kind, subjects=subjects)
    stmt = stmt.on_conflict_do_update(
        index_elements=[GroupSubjects.group, GroupSubjects.kind],
        set_={"subjects": stmt.excluded.subjects, "updated_at": func.now()},
    )
    await db.execute(stmt)
    return subjects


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
