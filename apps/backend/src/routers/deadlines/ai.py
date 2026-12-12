import httpx
from shared.status import AI_NOT_CONFIGURED, AI_UNAVAILABLE, INVALID_AI_RESPONSE

from settings.config import settings

TRANSPORT_ERRORS = (httpx.HTTPError, OSError)
RESPONSE_ERRORS = (ValueError, TypeError, KeyError, IndexError)


async def complete_json(system: str, user: str) -> str:
    config = settings.core.ai
    token = config.token.get_secret_value()
    if not token:
        raise AI_NOT_CONFIGURED
    try:
        async with httpx.AsyncClient(timeout=config.timeout) as client:
            response = await client.post(
                config.url,
                headers={"Authorization": f"Bearer {token}"},
                json={
                    "model": config.model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "response_format": {"type": "json_object"},
                    "temperature": 0,
                    "stream": False,
                    "thinking": {"type": "disabled"},
                },
            )
            response.raise_for_status()
    except TRANSPORT_ERRORS as exc:
        raise AI_UNAVAILABLE from exc
    try:
        choice = response.json()["choices"][0]
        content = choice["message"]["content"]
    except RESPONSE_ERRORS as exc:
        raise INVALID_AI_RESPONSE from exc
    if choice.get("finish_reason") != "stop" or not isinstance(content, str):
        raise INVALID_AI_RESPONSE
    if not content.strip():
        raise INVALID_AI_RESPONSE
    return content
