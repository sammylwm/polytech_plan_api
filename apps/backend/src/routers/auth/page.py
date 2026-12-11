import secrets

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(include_in_schema=False)

PAGE = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Вход в ЛК Политеха</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style nonce="{nonce}">
body{{font-family:system-ui,sans-serif;margin:0;padding:24px;
background:var(--tg-theme-bg-color,#fff);color:var(--tg-theme-text-color,#000)}}
form{{display:flex;flex-direction:column;gap:12px;max-width:360px;margin:auto}}
input,button{{font-size:16px;padding:12px;border-radius:10px;border:1px solid #8884}}
input{{background:var(--tg-theme-secondary-bg-color,#f4f4f5);color:inherit}}
button{{border:0;background:var(--tg-theme-button-color,#2481cc);
color:var(--tg-theme-button-text-color,#fff)}}
small{{opacity:.6}}
#msg{{min-height:1.4em}}
</style>
</head>
<body>
<form id="f">
<h3>Вход в личный кабинет</h3>
<input name="login" placeholder="Логин" autocomplete="username" required>
<input name="password" type="password" placeholder="Пароль" autocomplete="current-password" required>
<button id="b">Войти</button>
<div id="msg"></div>
<small>Пароль используется один раз для проверки и нигде не сохраняется.</small>
</form>
<script nonce="{nonce}">
const tg = window.Telegram && Telegram.WebApp;
if (tg) tg.ready();
const sid = new URLSearchParams(location.search).get("s") || "";
history.replaceState(null, "", location.pathname);
const form = document.getElementById("f");
const msg = document.getElementById("msg");
const btn = document.getElementById("b");
form.addEventListener("submit", async (e) => {{
  e.preventDefault();
  btn.disabled = true;
  msg.textContent = "Проверяю…";
  try {{
    const r = await fetch("/api/auth/login/", {{
      method: "POST",
      headers: {{"Content-Type": "application/json"}},
      body: JSON.stringify({{
        sid,
        login: form.login.value,
        password: form.password.value,
        init_data: tg ? tg.initData : ""
      }})
    }});
    const data = await r.json().catch(() => ({{}}));
    form.password.value = "";
    if (r.ok) {{
      form.replaceChildren(Object.assign(document.createElement("h3"),
        {{textContent: "Готово, возвращайся в бот"}}));
      if (tg) setTimeout(() => tg.close(), 1200);
      return;
    }}
    msg.textContent = typeof data.detail === "string" ? data.detail : "Ошибка входа";
  }} catch {{
    msg.textContent = "Сеть недоступна, попробуй ещё раз";
  }}
  btn.disabled = false;
}});
</script>
</body>
</html>"""


@router.get("/login", response_class=HTMLResponse)
async def login_page() -> HTMLResponse:
    nonce = secrets.token_urlsafe(16)
    return HTMLResponse(
        PAGE.format(nonce=nonce),
        headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": (
                "default-src 'none'; "
                f"script-src 'nonce-{nonce}' https://telegram.org; "
                f"style-src 'nonce-{nonce}'; "
                "connect-src 'self'; "
                "form-action 'none'; base-uri 'none'; "
                "frame-ancestors https://web.telegram.org https://*.telegram.org"
            ),
        },
    )
