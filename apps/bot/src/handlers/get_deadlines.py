from collections.abc import Iterator
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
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


def deadlines_keyboard(owner: int, start: date, end: date) -> InlineKeyboardMarkup:
    button = InlineKeyboardButton(
        text="Показать дедлайны",
        callback_data=f"schedule_tasks:{owner}:{start.isoformat()}:{end.isoformat()}",
    )
    return InlineKeyboardMarkup(inline_keyboard=[[button]])


async def send_attachments(ms: Message, tasks: list[DeadlineRead]) -> None:
    failed = 0
    for task in tasks:
        caption = f"{task.subject} · {task.date:%d.%m.%Y}"
        for attachment in task.attachments:
            kind, _, file_id = attachment.partition(":")
            if not file_id or kind not in {"photo", "document"}:
                failed += 1
                continue
            try:
                if kind == "photo":
                    await ms.answer_photo(file_id, caption=caption, parse_mode=None)
                else:
                    await ms.answer_document(file_id, caption=caption, parse_mode=None)
            except TelegramBadRequest:
                failed += 1
    if failed:
        await ms.answer(f"Не удалось отправить вложений: {failed}.")


@router.callback_query(F.data.startswith("schedule_tasks:"))
async def schedule_deadlines(
    callback: CallbackQuery, deadline_api: DeadlineApi
) -> None:
    ms = callback.message
    if not isinstance(ms, Message):
        await callback.answer("Сообщение недоступно.")
        return
    try:
        _, owner, first, last = (callback.data or "").split(":")
        start = date.fromisoformat(first)
        end = date.fromisoformat(last)
        if (end - start).days not in (0, 5):
            raise ValueError
    except ValueError:
        await callback.answer("Некорректный период.")
        return
    if owner != str(callback.from_user.id):
        await callback.answer(
            "Открой своё расписание через /day или /week.", show_alert=True
        )
        return
    await callback.answer()
    tasks = await deadline_api.get_deadlines(
        DeadlineRequest(start=start, end=end), callback.from_user.id
    )
    period = (
        f"{start:%d.%m.%Y}" if start == end else f"{start:%d.%m.%Y} - {end:%d.%m.%Y}"
    )
    for page in render_deadlines(tasks, f"Дедлайны · {period}", by_subject=False):
        await ms.answer_rich(page)
    await send_attachments(ms, tasks)
