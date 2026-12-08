from datetime import date

from routers.schedule.schemas import Lesson, ScheduleResponse

from .client import fetch_group, fetch_teacher
from .parser import expand, parse_grid, parse_teacher


async def get_schedule_student(group: str, start: date, end: date) -> ScheduleResponse:
    return await _schedule(group, start, end, session=False)


async def get_schedule_session(group: str, start: date, end: date) -> ScheduleResponse:
    return await _schedule(group, start, end, session=True)


async def get_schedule_teacher(
    teacher_id: str, start: date, end: date
) -> ScheduleResponse:
    lessons = parse_teacher(await fetch_teacher(teacher_id))
    return ScheduleResponse(lessons=expand(lessons, start, end))


async def get_lessons(
    group: str, start: date, end: date, session: bool = False
) -> list[Lesson]:
    return expand(await _fetch_lessons(group, session), start, end)


async def _schedule(
    group: str, start: date, end: date, session: bool
) -> ScheduleResponse:
    return ScheduleResponse(lessons=await get_lessons(group, start, end, session))


async def _fetch_lessons(group: str, session: bool) -> list[Lesson]:
    return parse_grid(await fetch_group(group, session))
