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
        data = await self.request("GET", "/", tg_uid=tg_uid, json=body.model_dump())
        return DeadlineRead.model_validate(data)

    async def create_deadline(self, body: DeadlineCreate, tg_uid: int) -> DeadlineRead:
        data = await self.request("POST", "/", tg_uid=tg_uid, json=body.model_dump())
        return DeadlineRead.model_validate(data)

    async def parse_deadline(self, body: DeadlineParse, tg_uid: int) -> DeadlineParsed:
        data = await self.request(
            "POST", "/parse/", tg_uid=tg_uid, json=body.model_dump()
        )
        return DeadlineParsed.model_validate(data)

    async def delete_deadline(self, tg_uid: int):
        await self.request("DELETE", f"/{tg_uid}/")
