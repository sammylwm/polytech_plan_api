from fastapi import APIRouter

from .auth.view import router as auth_router
from .deadlines.view import router as deadlines_router
from .schedule.view import router as schedule_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(schedule_router)
router.include_router(deadlines_router)
