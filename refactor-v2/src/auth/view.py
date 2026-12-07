from fastapi import APIRouter

from auth.schemas import AuthInLk

router = APIRouter(tags=["Auth"])


@router.post("/")
def check_login_with_password(data: AuthInLk):
    return {"login": data.login, "password": data.password}
