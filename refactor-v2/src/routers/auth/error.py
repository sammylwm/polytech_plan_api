from fastapi import status

from lib.error import AppHTTPException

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
