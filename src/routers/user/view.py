from fastapi import APIRouter

router = APIRouter(tags=["User"])


@router.get("/")
async def get_user():
    pass
