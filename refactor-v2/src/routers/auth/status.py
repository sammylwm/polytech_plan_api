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

LOGIN_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_410_GONE,
    detail="Ссылка для входа устарела. Запроси новую в боте",
)

INIT_DATA_INVALID = AppHTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Открой ссылку кнопкой из бота в своём Telegram",
)

TOO_MANY_ATTEMPTS = AppHTTPException(
    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
    detail="Слишком много попыток. Запроси новую ссылку в боте",
)

LK_UNAVAILABLE = AppHTTPException(
    status_code=status.HTTP_502_BAD_GATEWAY,
    detail="Личный кабинет не отвечает, попробуй позже",
)

BOT_FORBIDDEN = AppHTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Неверный секрет бота",
)
