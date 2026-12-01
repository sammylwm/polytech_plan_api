from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

LOGIN_PAGE = "https://old-e.mospolytech.ru/index.php"


def input_name(element):
    return (element.get("name") or "").strip()


def find_login_form(soup):
    for form in soup.find_all("form"):
        fields = form.find_all("input")
        password = next(
            (field for field in fields if field.get("type", "").lower() == "password"),
            None,
        )
        if password is None:
            continue
        username = next(
            (
                field
                for field in fields
                if field.get("type", "").lower() in ("text", "email")
                and input_name(field)
            ),
            None,
        )
        if username is not None and input_name(password):
            return form, username, password
    return None


def main():
    username = "f.e.lednev"
    password = "Stud100908146080!"
    if not username or not password:
        raise SystemExit(
            "Set MOSPOLYTECH_LOGIN and MOSPOLYTECH_PASSWORD environment variables"
        )

    with httpx.Client(follow_redirects=True, timeout=30) as client:
        page = client.get(LOGIN_PAGE)
        page.raise_for_status()
        soup = BeautifulSoup(page.text, "html.parser")
        result = find_login_form(soup)
        if result is None:
            raise SystemExit(
                "Login form was not present in the HTML. The page may build it with "
                "JavaScript; inspect the login request in browser DevTools Network."
            )

        form, username_field, password_field = result
        action = urljoin(str(page.url), form.get("action") or str(page.url))
        if urlparse(action).netloc != urlparse(LOGIN_PAGE).netloc:
            raise SystemExit(f"Refusing to send credentials to another host: {action}")

        payload = {}
        for field in form.find_all("input"):
            name = input_name(field)
            if not name or field.get("type", "").lower() in (
                "submit",
                "button",
                "file",
            ):
                continue
            payload[name] = field.get("value", "")
        payload[input_name(username_field)] = username
        payload[input_name(password_field)] = password

        method = (form.get("method") or "get").lower()
        if method == "post":
            response = client.post(action, data=payload)
        else:
            response = client.get(action, params=payload)
        response.raise_for_status()

        print(f"Final URL: {response.url}")
        print("Cookies:")
        for cookie in client.cookies.jar:
            print(f"{cookie.name}={cookie.value}")


if __name__ == "__main__":
    main()
