import asyncio
from typing import Any

import httpx
from shared.status import (
    GROUP_NOT_FOUND,
    INVALID_SCHEDULE,
    SCHEDULE_NOT_READY,
    TEACHER_NOT_FOUND,
    UPSTREAM_UNAVAILABLE,
)

BASE_URL = "https://rasp.dmami.ru"
TEACHER_URL = "https://kaf.dmami.ru/lessons/teacher-html"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Referer": f"{BASE_URL}/",
}
ATTEMPTS = 3
RETRY_DELAY = 1.5
RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
TRANSPORT_ERRORS = (httpx.HTTPError, OSError)


async def fetch_group(group: str, session: bool = False) -> dict[str, Any]:
    group = group.strip()
    if not group:
        raise GROUP_NOT_FOUND
    params = {"group": group, "session": int(session)}
    async with httpx.AsyncClient(
        base_url=BASE_URL,
        headers=HEADERS,
        timeout=25.0,
        follow_redirects=True,
    ) as client:
        response = await _request(client, "/site/group", params)
    return _payload(response)


async def fetch_teacher(teacher_id: str) -> str:
    async with httpx.AsyncClient(
        headers={"User-Agent": HEADERS["User-Agent"]},
        timeout=25.0,
        follow_redirects=True,
    ) as client:
        response = await _request(client, TEACHER_URL, {"id": teacher_id})
    html = response.text
    if "grid__lessons" not in html:
        raise TEACHER_NOT_FOUND
    return html


async def _request(
    client: httpx.AsyncClient, url: str, params: dict[str, Any]
) -> httpx.Response:
    for attempt in range(ATTEMPTS):
        try:
            response = await client.get(url, params=params)
        except TRANSPORT_ERRORS:
            if attempt + 1 == ATTEMPTS:
                raise UPSTREAM_UNAVAILABLE
            await asyncio.sleep(RETRY_DELAY * (attempt + 1))
            continue
        if response.status_code in RETRY_STATUSES:
            if attempt + 1 == ATTEMPTS:
                raise UPSTREAM_UNAVAILABLE
            await asyncio.sleep(RETRY_DELAY * (attempt + 1))
            continue
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError:
            raise UPSTREAM_UNAVAILABLE
        return response
    raise UPSTREAM_UNAVAILABLE


def _payload(response: httpx.Response) -> dict[str, Any]:
    try:
        data = response.json()
    except ValueError:
        raise INVALID_SCHEDULE
    if not isinstance(data, dict):
        raise INVALID_SCHEDULE
    if data.get("status") != "ok":
        message = str(data.get("message") or "")
        if not message:
            raise INVALID_SCHEDULE
        if "готово" in message:
            raise SCHEDULE_NOT_READY
        raise GROUP_NOT_FOUND
    if not isinstance(data.get("grid"), dict):
        raise INVALID_SCHEDULE
    return data
