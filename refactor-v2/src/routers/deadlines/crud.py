import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from routers.schedule.crud import get_schedule_student, get_subjects

from .ai import complete_json
from .promt import PARSE_PROMPT
from .schemas import AIDeadline, DeadlineParsed
from .status import DATE_OR_TASK_REQUIRED, INVALID_AI_RESPONSE, SUBJECT_REQUIRED

TIMEZONE = ZoneInfo("Europe/Moscow")
LOOKAHEAD = timedelta(days=30)

WEEKDAYS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)


async def parse_deadline(db: AsyncSession, group: str, text: str) -> DeadlineParsed:
    today = datetime.now(TIMEZONE).date()
    subjects = await get_subjects(db, group)
    nearest = await _nearest_lessons(db, group, today)
    payload = {
        "today": f"{today.isoformat()} {WEEKDAYS[today.weekday()]}",
        "subjects": [
            {"id": index, "name": name, "next": nearest.get(name)}
            for index, name in enumerate(subjects)
        ],
        "text": text,
    }
    content = await complete_json(
        PARSE_PROMPT, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    )
    try:
        parsed = AIDeadline.model_validate_json(content)
    except ValidationError as exc:
        raise INVALID_AI_RESPONSE from exc
    if parsed.subject is None or not 0 <= parsed.subject < len(subjects):
        raise SUBJECT_REQUIRED
    homework = parsed.homework.strip()
    if parsed.date is None or not homework:
        raise DATE_OR_TASK_REQUIRED
    return DeadlineParsed(
        subject=subjects[parsed.subject], date=parsed.date, homework=homework
    )


async def _nearest_lessons(db: AsyncSession, group: str, today: date) -> dict[str, str]:
    schedule = await get_schedule_student(
        db, group, today + timedelta(days=1), today + LOOKAHEAD
    )
    nearest: dict[str, str] = {}
    for lesson in sorted(schedule.lessons, key=lambda item: item.date_lesson or today):
        if lesson.date_lesson is not None:
            nearest.setdefault(lesson.subject, lesson.date_lesson.isoformat())
    return nearest
