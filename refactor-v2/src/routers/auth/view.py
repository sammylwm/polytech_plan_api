from fastapi import APIRouter

from lib.error import build_responses

from . import crud
from .schemas import AuthInLk, AuthResponse
from .status import (
    FIO_NOT_FOUND,
    GROUP_NOT_FOUND,
    INVALID_CREDENTIALS,
)

router = APIRouter(tags=["Auth"])


@router.post(
    "/", responses=build_responses(GROUP_NOT_FOUND, FIO_NOT_FOUND, INVALID_CREDENTIALS)
)
async def check_login_with_password(data: AuthInLk) -> AuthResponse:
    return await crud.check_login_with_passord_crud(**data.model_dump())
