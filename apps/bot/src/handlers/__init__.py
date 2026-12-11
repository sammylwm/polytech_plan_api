from aiogram import Router

from . import (
    auth,
    common,
)

router = Router()

router.include_routers(
    common.router,
    auth.router,
)
