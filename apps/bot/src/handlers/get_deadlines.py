from collections.abc import Iterator
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import (
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichMessage,
    Message,
)
from shared.deadline import DeadlineRead, DeadlineRequest

from core import DeadlineApi

router = Router()


def render_deadlines(
    tasks: list[DeadlineRead], title: str, *, by_subject: bool
) -> Iterator[InputRichMessage]:
    header = InputRichBlockSectionHeading(text=title, size=1)
    if not tasks:
        yield InputRichMessage(
            blocks=[header, InputRichBlockParagraph(text="Дедлайнов нет.")]
        )
        return

    if by_subject:
        tasks = sorted(tasks, key=lambda t: (t.subject.casefold(), t.date, t.id))
    else:
        tasks = sorted(tasks, key=lambda t: (t.date, t.subject.casefold(), t.id))

    blocks: list = [header]
    previous = None
    length = 0
    for task in tasks:
        day = task.date.strftime("%d.%m.%Y")
        group, label = (task.subject, day) if by_subject else (day, task.subject)
        line = f"{label} - {task.homework}"
        if len(blocks) >= 40 or length + len(group) + len(line) > 3500:
            yield InputRichMessage(blocks=blocks)
            blocks = [header]
            length = 0
            previous = None
        if group.casefold() != previous:
            blocks.append(InputRichBlockSectionHeading(text=group, size=2))
            length += len(group)
            previous = group.casefold()
        blocks.append(InputRichBlockParagraph(text=line))
        length += len(line)
    yield InputRichMessage(blocks=blocks)


@router.message(Command("get_deadlines"))
async def get_deadlines(ms: Message, deadline_api: DeadlineApi) -> None:
    """Дедлайны на текущую неделю"""
    if ms.from_user is None:
        return
    today = datetime.now(ZoneInfo("Europe/Moscow")).date()
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)
    period = DeadlineRequest(start=monday, end=sunday)
    tasks = await deadline_api.get_deadlines(period, ms.from_user.id)
    title = f"Дедлайны на неделю · {monday:%d.%m} - {sunday:%d.%m.%Y}"
    for page in render_deadlines(tasks, title, by_subject=False):
        await ms.answer_rich(page)


@router.message(Command("all_deadlines"))
async def all_deadlines(ms: Message, deadline_api: DeadlineApi) -> None:
    """Все дедлайны по предметам"""
    if ms.from_user is None:
        return
    period = DeadlineRequest(start=date.min, end=date.max)
    tasks = await deadline_api.get_deadlines(period, ms.from_user.id)
    for page in render_deadlines(tasks, "Все дедлайны", by_subject=True):
        await ms.answer_rich(page)
