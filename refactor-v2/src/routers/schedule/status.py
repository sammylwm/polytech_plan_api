from fastapi import status

from lib.error import AppHTTPException

END_AFTER_START = AppHTTPException(
    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    detail="end should be >= start",
)

LESSON_REQUIRES_DATE = AppHTTPException(
    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    detail="Lesson requires a date or weekday",
)

GROUP_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Группа не найдена",
)

TEACHER_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Преподаватель не найден",
)

SCHEDULE_NOT_READY = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Расписание для группы ещё не опубликовано",
)

UPSTREAM_UNAVAILABLE = AppHTTPException(
    status_code=status.HTTP_502_BAD_GATEWAY,
    detail="Сервис расписания недоступен",
)

INVALID_SCHEDULE = AppHTTPException(
    status_code=status.HTTP_502_BAD_GATEWAY,
    detail="Сервис расписания вернул некорректные данные",
)
