from shared.auth import AuthInLk, AuthResponse, LoginCreate, LoginStatus, LoginSubmit

from settings.config import settings

from .api import BaseApi


class AuthApi(BaseApi):
    prefix = "/auth"

    async def check_data(self, body: AuthInLk) -> AuthResponse:
        data = await self.request("POST", "/", json=body.model_dump())
        return AuthResponse.model_validate(data)

    async def create_session(self) -> LoginCreate:
        data = await self.request(
            "POST",
            "/sessions/",
            json={"x-bot-secret": settings.core.api.bot_secret.get_secret_value()},
        )
        return LoginCreate.model_validate(data)

    async def get_login_session(self) -> LoginStatus:
        data = await self.request(
            "GET",
            f"/sessions/{settings.app.token.get_secret_value()}/",
            json={"x-bot-secret": settings.core.api.bot_secret.get_secret_value()},
        )
        return LoginStatus.model_validate(data)

    async def submit_login(self, body: LoginSubmit) -> LoginStatus:
        data = await self.request("POST", "/login/", json=body.model_dump())
        return LoginStatus.model_validate(data)
