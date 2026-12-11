from shared.user import UserRemindersRequest, UserRequest, UserResponse

from core.api import BaseApi


class UserApi(BaseApi):
    prefix = "/user"

    async def get_user(self, tg_uid: int) -> UserResponse:
        data = await self.request("GET", "/get/", params={"tg_uid": tg_uid})
        return UserResponse.model_validate(data)

    async def create_user(self, body: UserRequest) -> UserResponse:
        data = await self.request("POST", "/", json=body.model_dump())
        return UserResponse.model_validate(data)

    async def patch_user(self, body: UserRemindersRequest, tg_uid: int) -> UserResponse:
        data = await self.request(
            "PATCH",
            "/",
            params={"tg_uid": tg_uid},
            json=body.model_dump(mode="json", exclude_none=True, exclude_unset=True),
        )
        return UserResponse.model_validate(data)

    async def delete_user(self, tg_uid: int):
        await self.request("DELETE", "/", params={"tg_uid": tg_uid})
