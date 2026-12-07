from fastapi import APIRouter

from auth import crud
from auth.error import (
    FIO_NOT_FOUND,
    GROUP_NOT_FOUND,
    INVALID_CREDENTIALS,
    build_responses,
)
from auth.schemas import AuthInLk, AuthResponse

router = APIRouter(tags=["Auth"])


@router.post(
    "/", responses=build_responses(GROUP_NOT_FOUND, FIO_NOT_FOUND, INVALID_CREDENTIALS)
)
async def check_login_with_password(data: AuthInLk) -> AuthResponse:
    return await crud.check_login_with_passord_crud(**data.model_dump())
