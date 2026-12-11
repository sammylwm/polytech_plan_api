from aiogram import Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

from core.api import AppApiError
from core.auth import AuthApi
from core.user import UserApi

from .web_login import start_web_login

router = Router()


@router.message(Command("login"))
async def login(ms: Message, user_api: UserApi, auth_api: AuthApi):
    """вход в свой аккаунт"""
    try:
        await user_api.get_user(ms.from_user.id)
    except AppApiError:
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
