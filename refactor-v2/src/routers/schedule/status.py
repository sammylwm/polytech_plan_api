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
