from fastapi import HTTPException, status
from pydantic import BaseModel


class ErrorSchema(BaseModel):
    detail: str


class AppHTTPException(HTTPException):
    def __init__(self, status_code: int, detail: str, name: str | None = None):
        super().__init__(status_code=status_code, detail=detail)
        self.name = name or detail


def build_responses(*errors: AppHTTPException) -> dict:
    responses: dict = {}

    for err in errors:
        code = err.status_code
        if code not in responses:
            responses[code] = {
                "model": ErrorSchema,
                "description": err.detail,
                "content": {"application/json": {"examples": {}}},
            }
        else:
            responses[code]["description"] += f" / {err.detail}"

        responses[code]["content"]["application/json"]["examples"][err.name] = {
            "summary": err.name,
            "value": {"detail": err.detail},
        }

    return responses


FIO_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Фамилия не найдена",
)

GROUP_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Номер группы не найден",
)

INVALID_CREDENTIALS = AppHTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Неверный логин или пароль",
)
