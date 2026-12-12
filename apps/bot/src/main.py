import asyncio

import httpx
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums.parse_mode import ParseMode
from aiogram.types import ErrorEvent

from commands import collect_commands
from core.api import ApiClient
from error import on_error
from handlers import router
from midleware import ApiMiddleware
from settings.config import settings

dp = Dispatcher()
dp.include_router(router)
http_client = httpx.AsyncClient()
api_client = ApiClient(base_url=settings.core.api.path, client=http_client)


@dp.errors()
async def on_error_handler(event: ErrorEvent):
    await on_error(event)


async def main():
    bot = Bot(
        settings.app.token.get_secret_value(),
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp.update.outer_middleware(ApiMiddleware(api_client))
    await bot.set_my_commands(collect_commands(dp))
    await bot.send_message(chat_id=8364931329, text="Бот успешно запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
