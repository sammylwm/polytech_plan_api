from collections.abc import Mapping

from pydantic import BaseModel

STUDENT_GROUP = r"[0-9]{3}-[0-9]{3,4}"
GROUP_PATTERN = rf"^(?:{STUDENT_GROUP}|[0-9]+)$"


class ErrorSchema(BaseModel):
    detail: str


class AppHTTPException(Exception):
    def __init__(
        self,
        status_code: int,
        detail: str,
        name: str | None = None,
        headers: Mapping[str, str] | None = None,
    ):
        super().__init__(detail)  # str(exc) == detail
        self.status_code = status_code
        self.detail = detail
        self.name = name or detail
        self.headers = headers

    def fresh(self) -> "AppHTTPException":
        return type(self)(
            self.status_code,
            self.detail,
            self.name,
            dict(self.headers) if self.headers else None,
        )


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
