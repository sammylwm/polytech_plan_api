import httpx


class ApiError(Exception):
    def __init__(self, status_code: int, detail: str, name: str | None = None) -> None:
        self.status_code = status_code
        self.detail = detail
        self.name = name
        super().__init__(f"API error {status_code}: {detail}")


class AppApiError(ApiError):
    """Ошибка из каталога AppHTTPException, name пришёл с сервера."""


class ApiClient:
    def __init__(
        self, base_url: str, client: httpx.AsyncClient, prefix: str = "/api"
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.prefix = "/" + prefix.strip("/")
        self._client = client

    async def request(self, method: str, path: str, **kwargs) -> dict:
        url = f"{self.base_url}{self.prefix}/{path.lstrip('/')}"
        response = await self._client.request(method, url, **kwargs)
        if response.status_code >= 400:
            try:
                payload = response.json()
            except ValueError:
                payload = {}

            detail = payload.get("detail", response.text)
            if not isinstance(detail, str):
                detail = "Некорректные данные запроса"

            name = payload.get("name")
            if name:
                raise AppApiError(response.status_code, detail, name)
            raise ApiError(response.status_code, detail)
        return response.json()


class BaseApi:
    prefix: str = ""

    def __init__(self, api: ApiClient) -> None:
        self._api = api

    async def request(
        self,
        method: str,
        path: str,
        tg_uid: int | None = None,
        headers: dict[str, str] | None = None,
        **kwargs,
    ) -> dict:
        full_path = (
            f"{self.prefix.rstrip('/')}/{path.lstrip('/')}" if self.prefix else path
        )
        if tg_uid is not None:
            headers = {**(headers or {}), "tg_uid": str(tg_uid)}
        return await self._api.request(method, full_path, headers=headers, **kwargs)
