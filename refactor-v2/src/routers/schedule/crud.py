from datetime import date

from routers.schedule.schemas import ScheduleResponse


async def get_schedule_student(group: str, start: date, end: date) -> ScheduleResponse:
    pass


async def get_schedule_teacher(group: str, start: date, end: date) -> ScheduleResponse:
    pass
