from fastapi import status

from lib.error import AppHTTPException

USER_ALREADY_EXISTS = AppHTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail="user already exists",
)

USER_NOT_FOUND = AppHTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="user not found",
)
