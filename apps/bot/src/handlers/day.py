from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import InputRichMessage, Message
from shared.schedule import ScheduleRequest, ScheduleResponse

from core import ScheduleApi, UserApi

router = Router()
weekdays = (
    "понедельник",
    "вторник",
    "среда",
    "четверг",
    "пятница",
    "суббота",
    "воскресенье",
)


@router.message(Command("day", "nextday"))
async def day(
    ms: Message, command: CommandObject, schedule_api: ScheduleApi, user_api: UserApi
):
    """получение расписания на этот день"""
    day = datetime.now(ZoneInfo("Europe/Moscow")).date()
    if command.command == "nextday":
        day += timedelta(days=1)
    schedule = await schedule_api.get_schedule(
        ScheduleRequest(start=day, end=day), tg_uid=ms.from_user.id
    )
    await ms.answer_rich(InputRichMessage(markdown=render_day(day, schedule)))


def render_day(day: date, schedule: ScheduleResponse):
    lessons = schedule.lessons
    parts = [
        "# 🗓 Твой учебный день",
        f"## {day:%d.%m.%Y} · {weekdays[day.weekday()].capitalize()}",
        f"📚 Занятий: **{len(lessons)}**",
        "---",
        "## 📚 Расписание занятий",
    ]
    if lessons:
        for index, lesson in enumerate(lessons):
            if index:
                parts.append("---")
            parts.extend(
                [
                    f"### {lesson.pair} пара",
                    f"🕒 **{(lesson.pair_time)}**",
                    f"**{(lesson.subject)}**",
                ]
            )
            parts.append(f"📖 {(lesson.type)}")
            parts.append(f"👤 {(lesson.teacher)}")
            if lesson.groups:
                parts.append(f"👥 Группы: {(', '.join(lesson.groups))}")
            rooms = ", ".join(lesson.rooms)
            parts.append(f"📍 {(rooms or 'Аудитория не указана')}")
    else:
        parts.append("> ☕ На эту дату занятий нет.")
    parts.append("---")
    return "\n\n".join(parts)
