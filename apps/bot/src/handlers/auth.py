from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputRichMessage,
    Message,
)

from core.api import AppApiError
from core.auth import AuthApi
from core.user import UserApi

from .web_login import start_web_login

router = Router()


DELETE_ACCOUNT = "account:delete"


def delete_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="выйти из аккаунта", callback_data=DELETE_ACCOUNT
                )
            ]
        ]
    )


@router.message(Command("login"))
async def login(ms: Message, user_api: UserApi, auth_api: AuthApi):
    """вход в свой аккаунт"""
    try:
        await user_api.get_user(ms.from_user.id)
        await ms.answer(
            "Ты уже вошёл в личный кабинет.\n\n"
            "Хочешь привязать другой аккаунт? Выйди из текущего и войди заново.",
            reply_markup=delete_keyboard(),
        )

    except AppApiError as exc:
        if exc.name != "USER_NOT_FOUND":
            raise
        await ms.answer_rich(
            InputRichMessage(
                markdown=(
                    "# 🎓 Давай познакомимся!\n\n"
                    "Войди в личный кабинет, чтобы продолжить. "
                    "Логин и пароль не нужно отправлять в чат."
                )
            )
        )
        await start_web_login(ms, auth_api)


@router.callback_query(F.data == DELETE_ACCOUNT)
async def confirm_delete(cb: CallbackQuery, user_api: UserApi, auth_api: AuthApi):
    await cb.answer()
    await user_api.delete_user(cb.from_user.id)

    if cb.message is not None:
        await cb.message.edit_text(
            "Аккаунт удалён. Войди заново, чтобы продолжить.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[]),
        )
        await start_web_login(cb.message, auth_api)
