from aiogram import Router

from . import (
    auth,
    common,
    day,
    exit,
    profile,
    week,
)

router = Router()

router.include_routers(
    common.router,
    week.router,
    auth.router,
    profile.router,
    exit.router,
    day.router,
)
