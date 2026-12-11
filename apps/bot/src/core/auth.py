from shared.auth import (
    AuthInLk,
    AuthResponse,
    LoginCreate,
    LoginLink,
    LoginStatus,
    LoginSubmit,
)

from settings.config import settings

from .api import BaseApi


class AuthApi(BaseApi):
    prefix = "/auth"

    async def check_data(self, body: AuthInLk) -> AuthResponse:
        data = await self.request("POST", "/", json=body.model_dump())
        return AuthResponse.model_validate(data)

    async def create_session(self, body: LoginCreate) -> LoginLink:
        data = await self.request(
            "POST",
            "/sessions/",
            headers={"x-bot-secret": settings.core.api.bot_secret.get_secret_value()},
            json=body.model_dump(),
        )
        return LoginLink.model_validate(data)

    async def get_login_session(self, link_id: str) -> LoginStatus:
        data = await self.request(
            "GET",
            f"/sessions/{link_id}/",
            headers={"x-bot-secret": settings.core.api.bot_secret.get_secret_value()},
        )
        return LoginStatus.model_validate(data)

    async def submit_login(self, body: LoginSubmit) -> LoginStatus:
        data = await self.request("POST", "/login/", json=body.model_dump())
        return LoginStatus.model_validate(data)
