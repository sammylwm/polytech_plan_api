import argparse
import asyncio
import re
from datetime import date
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

from polytech_api.parser.schedule import get_schedule_period

PORTAL_URL = "https://old-e.mospolytech.ru/index.php?p=rasp"
GROUP_HTML_URL = "https://rasp.dmami.ru/site/group-html"
SESSION_COOKIE = "e226f7b6d8e047e02b0f2fcf3b883afc"

parser = argparse.ArgumentParser()
parser.add_argument("--from", dest="date_from", type=date.fromisoformat)
parser.add_argument("--to", dest="date_to", type=date.fromisoformat)
args = parser.parse_args()
if (args.date_from is None) != (args.date_to is None):
    raise SystemExit("Укажи обе даты: --from YYYY-MM-DD --to YYYY-MM-DD")
if args.date_from and args.date_to and args.date_to < args.date_from:
    raise SystemExit("Дата окончания должна быть не раньше даты начала")

with httpx.Client(
    cookies={"MPU_LK_SESSID": SESSION_COOKIE},
    follow_redirects=True,
    timeout=30,
) as client:
    portal_response = client.get(PORTAL_URL)
    portal_response.raise_for_status()
    Path("rasp.html").write_text(portal_response.text, encoding="utf-8")

    group_match = re.search(
        r"encodeURIComponent\(['\"]([^'\"]+)['\"]\)", portal_response.text
    )
    if group_match is None:
        raise SystemExit("Не удалось найти номер группы в странице кабинета")

    group = group_match.group(1)

if args.date_from and args.date_to:
    lessons = asyncio.run(get_schedule_period(group, args.date_from, args.date_to))
    if not lessons:
        print(f"На период {args.date_from} - {args.date_to} занятий нет")
    for lesson in lessons:
        print(
            f"{lesson.date} {lesson.start}-{lesson.end} | {lesson.subject} | "
            f"{lesson.type} | {lesson.teacher} | "
            f"{', '.join(lesson.rooms) if lesson.rooms else 'аудитория не указана'}"
        )
    raise SystemExit(0)

with httpx.Client(timeout=30, follow_redirects=True) as schedule_client:
    token_match = re.search(r"[&?]token=([\w-]+)", portal_response.text)
    if token_match is None:
        raise SystemExit("Не удалось найти token для загрузки расписания")
    schedule_response = schedule_client.get(
        GROUP_HTML_URL,
        params={"group": group, "token": token_match.group(1)},
        headers={"Referer": PORTAL_URL},
    )
    schedule_response.raise_for_status()
    Path("schedule.html").write_text(schedule_response.text, encoding="utf-8")

soup = BeautifulSoup(schedule_response.text, "html.parser")
days = soup.select(".schedule-day")
if not days:
    print(
        BeautifulSoup(schedule_response.text, "html.parser").get_text("\n", strip=True)
    )
    raise SystemExit(
        "Блоки расписания .schedule-day не найдены; HTML сохранён в schedule.html"
    )

print(f"Группа: {group}")
for day in days:
    day_name = day.select_one(".schedule-day__title")
    print(f"\n{day_name.get_text(' ', strip=True) if day_name else 'День'}")
    for pair in day.select(".pair"):
        time = pair.select_one(".time")
        time_text = time.get_text(" ", strip=True) if time else "Время не указано"
        for lesson in pair.select(".schedule-lesson"):
            subject = lesson.select_one(".bold.small")
            teacher = lesson.select_one(".teacher")
            dates = lesson.select_one(".schedule-dates")
            rooms = [
                room.get_text(" ", strip=True)
                for room in lesson.select(".schedule-auditory")
                if room.get_text(" ", strip=True)
            ]
            link = lesson.select_one("a[href]")
            print(f"  {time_text}")
            print(
                f"    Предмет: {subject.get_text(' ', strip=True) if subject else 'не указан'}"
            )
            print(
                f"    Преподаватель: {teacher.get_text(' ', strip=True) if teacher else 'не указан'}"
            )
            print(f"    Аудитория: {', '.join(rooms) if rooms else 'не указана'}")
            if dates:
                print(f"    Даты: {dates.get_text(' ', strip=True)}")
            if link:
                print(f"    Ссылка: {link.get('href')}")

print("\nИсходная страница сохранена в rasp.html")
print("HTML расписания сохранён в schedule.html")
