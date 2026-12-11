from shared.schedule import ScheduleRequest, ScheduleResponse

from .api import BaseApi


class ScheduleApi(BaseApi):
    prefix = "/schedule"

    async def get_schedule(
        self,
        body: ScheduleRequest,
        tg_uid: int,
    ) -> ScheduleResponse:
        data = await self.request(
            "GET",
            "/",
            tg_uid=tg_uid,
            json=body.model_dump(),
        )
        return ScheduleResponse.model_validate(data)
