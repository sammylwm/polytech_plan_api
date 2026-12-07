import asyncio
import os

from polytech_api.parser.lk import login_lk


async def main():
    login = os.environ.get("MOSPOLYTECH_LOGIN")
    password = os.environ.get("MOSPOLYTECH_PASSWORD")
    if not login or not password:
        raise SystemExit(
            "Set MOSPOLYTECH_LOGIN and MOSPOLYTECH_PASSWORD environment variables"
        )
    print(await login_lk(login, password))


if __name__ == "__main__":
    asyncio.run(main())
