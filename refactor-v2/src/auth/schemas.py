from pydantic import BaseModel


class AuthInLk(BaseModel):
    login: str
    password: str


class AuthResponse(BaseModel):
    fio: str
    group: str
