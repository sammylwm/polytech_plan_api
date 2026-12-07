import asyncio
import json

import httpx
from bs4 import BeautifulSoup

BASE_URL = "https://old-e.mospolytech.ru/index.php"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


async def login(client: httpx.AsyncClient, username: str, password: str) -> None:
    # 1. Получаем начальные куки и при необходимости CSRF-токен
    init_resp = await client.get(BASE_URL)
    init_resp.raise_for_status()

    # 2. Отправляем данные авторизации (уточните имена полей в DevTools -> Network -> Payload)
    payload = {"ulogin": username, "upassword": password, "auth_action": "userlogin"}

    auth_resp = await client.post(BASE_URL, data=payload)
    auth_resp.raise_for_status()

    if "Неверный логин" in auth_resp.text or "Вход в личный кабинет" in auth_resp.text:
        raise ValueError(
            "Ошибка авторизации: проверьте логин, пароль или имена полей формы."
        )


async def fetch_section(client: httpx.AsyncClient, page_param: str) -> tuple[str, str]:
    # Запрашиваем нужный раздел (например, ?p=marks)
    resp = await client.get(BASE_URL, params={"p": page_param})
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    full_name = soup.find("h4", style="font-size:20px;")
    if full_name is None:
        raise ValueError("Фамилия не найдена в ответе сайта")
    group_link = soup.find("a", href="?p=group", title="Посмотреть одногруппников")
    if group_link is None:
        with open("options.json") as file:
            options = json.load(file)
        value = options.get(full_name.get_text())
        if value is None:
            raise ValueError("Номер группы не найден в ответе сайта")
        group_link = value
    else:
        group_link = group_link.get_text(strip=True)

    return full_name.get_text(), group_link


async def main():
    # follow_redirects=True обязателен, так как при входе сервер делает редирект
    async with httpx.AsyncClient(
        headers=HEADERS, follow_redirects=True, timeout=15.0
    ) as client:
        # await login(client, "v.s.nikolskij", "RqbfKjs1U9!")
        await login(client, "f.e.lednev", "Stud100908146080!")

        surname, group = await fetch_section(client, "")
        print(f"Фамилия: {surname}")
        print(f"Группа: {group}")


if __name__ == "__main__":
    asyncio.run(main())
