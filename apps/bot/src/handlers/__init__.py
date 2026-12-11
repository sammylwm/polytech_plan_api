from aiogram import Router

from . import (
    auth,
    common,
    exit,
    profile,
)

router = Router()

router.include_routers(
    common.router,
    auth.router,
    profile.router,
    exit.router,
)
