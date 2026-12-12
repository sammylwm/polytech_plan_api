from aiogram import Router

from . import (
    auth,
    common,
    deadline,
    delete_deadline,
    exit,
    get_deadlines,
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
    deadline.router,
    delete_deadline.router,
    get_deadlines.router,
)
