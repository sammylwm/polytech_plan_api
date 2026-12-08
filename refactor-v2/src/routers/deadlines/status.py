from fastapi import status

from lib.error import AppHTTPException

END_AFTER_START = AppHTTPException(
    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    detail="end should be >= start",
)

SUBJECT_REQUIRED = AppHTTPException(
    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    detail="Не удалось определить предмет. По какому предмету этот дедлайн?",
    name="SUBJECT_REQUIRED",
)

SUBJECT_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Предмет не найден в расписании",
    name="SUBJECT_NOT_FOUND",
)

DEADLINE_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Дедлайн не найден",
    name="DEADLINE_NOT_FOUND",
)

DATE_OR_TASK_REQUIRED = AppHTTPException(
    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    detail="Не удалось определить дату или задание. Укажи их в тексте дедлайна.",
    name="DATE_OR_TASK_REQUIRED",
)

AI_NOT_CONFIGURED = AppHTTPException(
    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
    detail="AI-сервис не настроен",
    name="AI_NOT_CONFIGURED",
)

AI_UNAVAILABLE = AppHTTPException(
    status_code=status.HTTP_502_BAD_GATEWAY,
    detail="AI-сервис недоступен",
    name="AI_UNAVAILABLE",
)

INVALID_AI_RESPONSE = AppHTTPException(
    status_code=status.HTTP_502_BAD_GATEWAY,
    detail="AI-сервис вернул некорректный ответ",
    name="INVALID_AI_RESPONSE",
)
