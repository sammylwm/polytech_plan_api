from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from core import ApiClient, AuthApi, DeadlineApi, ScheduleApi, UserApi


class ApiMiddleware(BaseMiddleware):
    def __init__(self, client: ApiClient) -> None:
        self.client = client

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["user_api"] = UserApi(self.client)
        data["schedule_api"] = ScheduleApi(self.client)
        data["deadline_api"] = DeadlineApi(self.client)
        data["auth_api"] = AuthApi(self.client)
        return await handler(event, data)
