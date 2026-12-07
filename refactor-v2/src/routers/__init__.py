from fastapi import APIRouter

from .auth.view import router as auth_router

router = APIRouter()
router.include_router(auth_router)
