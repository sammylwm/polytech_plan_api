from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import db_helper

router = APIRouter(tags=["User"])


@router.post("/")
async def create_user(db: Annotated[AsyncSession, Depends(db_helper.session_getter)]):
    pass
