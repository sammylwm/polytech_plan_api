from shared.deadline import (
    DeadlineCreate,
    DeadlineParse,
    DeadlineParsed,
    DeadlineRead,
    DeadlineRequest,
)

from core.api import BaseApi


class DeadlineApi(BaseApi):
    prefix = "/deadlines"

    async def get_deadlines(self, body: DeadlineRequest, tg_uid: int) -> DeadlineRead:
        return await self.request(
            "GET",
            "/",
            response_model=DeadlineRead,
            tg_uid=tg_uid,
            json=body,
        )

    async def create_deadline(self, body: DeadlineCreate, tg_uid: int) -> DeadlineRead:
        return await self.request(
            "POST", "/", response_model=DeadlineRead, tg_uid=tg_uid, json=body
        )

    async def parse_deadline(self, body: DeadlineParse, tg_uid: int) -> DeadlineParsed:
        return await self.request(
            "POST",
            "/parse/",
            response_model=DeadlineParsed,
            tg_uid=tg_uid,
            json=body,
        )

    async def delete_deadline(self, tg_uid: int):
        await self.request("DELETE", f"/{tg_uid}/")
