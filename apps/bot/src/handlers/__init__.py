from aiogram import Router

from . import (
    auth,
    common,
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
)
