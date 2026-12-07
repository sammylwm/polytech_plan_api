from pydantic import BaseModel


class AuthInLk(BaseModel):
    login: str
    password: str
