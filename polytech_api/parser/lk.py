import re
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from .schedule import PAIR_TIMES, expand
from .schemas import Lesson

LOGIN_URL = "https://old-e.mospolytech.ru/index.php"
SCHEDULE_PAGE_URL = "https://old-e.mospolytech.ru/index.php?p=rasp"
TEACHERS_PAGE_URL = "https://old-e.mospolytech.ru/index.php?p=rasp_teachers"
GROUP_HTML_URL = "https://rasp.dmami.ru/site/group-html"
TEACHER_HTML_URL = "https://kaf.dmami.ru/lessons/teacher-html"
COOKIE_NAME = "MPU_LK_SESSID"
WEEKDAYS = {
    "понедельник": 1,
    "вторник": 2,
    "среда": 3,
    "четверг": 4,
    "пятница": 5,
    "суббота": 6,
    "воскресенье": 7,
}
MONTHS = {
    "янв": 1,
    "фев": 2,
    "мар": 3,
    "апр": 4,
    "май": 5,
    "июн": 6,
    "июл": 7,
    "авг": 8,
    "сен": 9,
    "окт": 10,
    "ноя": 11,
    "дек": 12,
}


class LKError(Exception):
    pass


def _named_inputs(form):
    return [field for field in form.find_all("input") if field.get("name")]


def _login_form(soup):
    for form in soup.find_all("form"):
        fields = _named_inputs(form)
        password = next(
            (field for field in fields if field.get("type", "").lower() == "password"),
            None,
        )
        username = next(
            (
                field
                for field in fields
                if field.get("type", "").lower() in ("text", "email")
            ),
            None,
        )
        if username is not None and password is not None:
            return form, username, password
    return None


def _page_schedule_params(page_text):
    group = re.search(r"encodeURIComponent\(['\"]([^'\"]+)['\"]\)", page_text)
    token = re.search(r"[&?]token=([\w-]+)", page_text)
    if group is None or token is None:
        return None
    return group.group(1), token.group(1)


def _account_name(*page_texts):
    pattern = re.compile(
        r"([А-ЯЁ][а-яё-]+(?:\s+[А-ЯЁ][а-яё-]+){1,2})\s+Дата\s+рождения\s*:?\s+",
        re.IGNORECASE,
    )
    for page_text in page_texts:
        text = BeautifulSoup(page_text, "html.parser").get_text(" ", strip=True)
        match = pattern.search(text)
        if match:
            return re.sub(r"\s+", " ", match.group(1)).strip()
    return None


def _teacher_id(page_text, teacher_name):
    def normalize(value):
        return re.sub(
            r"[^a-zа-яё0-9]+", " ", value.casefold().replace("ё", "е")
        ).split()

    def find_matches(options):
        teacher_parts = normalize(teacher_name)
        exact_matches = []
        partial_matches = []
        for option in options:
            teacher_id = option.get("value", "").strip()
            if not teacher_id or teacher_id == "0":
                continue
            option_name = normalize(option.get_text(" ", strip=True))
            if option_name == teacher_parts:
                exact_matches.append(teacher_id)
                continue
            if len(teacher_parts) < 2 or len(option_name) < 2:
                continue
            if option_name[:2] != teacher_parts[:2]:
                continue
            teacher_middle = teacher_parts[2:]
            option_middle = option_name[2:]
            if len(option_middle) > len(teacher_middle):
                continue
            if all(
                teacher_middle[index].startswith(option_part)
                or option_part.startswith(teacher_middle[index])
                for index, option_part in enumerate(option_middle)
            ):
                partial_matches.append(teacher_id)
        return exact_matches or partial_matches

    soup = BeautifulSoup(page_text, "html.parser")
    options = soup.select("#pps_select option[value]") or soup.select(
        "select option[value]"
    )
    matches = find_matches(options)
    if matches:
        return matches[0]
    cached_page = Path(__file__).with_name("teachers.html")
    cached_options = []
    if cached_page.is_file():
        cached_soup = BeautifulSoup(
            cached_page.read_text(encoding="utf-8"), "html.parser"
        )
        cached_options = cached_soup.select("#pps_select option[value]")
        matches = find_matches(cached_options)
        if matches:
            return matches[0]
    raise LKError(
        f"Преподаватель «{teacher_name}» не найден в списке расписаний "
        f"(загружено вариантов: {len(options)}, кэш: {len(cached_options)})"
    )


async def login_lk(login: str, password: str) -> tuple[str, str]:
    async with httpx.AsyncClient(follow_redirects=True, timeout=30) as client:
        page = await client.get(LOGIN_URL)
        page.raise_for_status()
        soup = BeautifulSoup(page.text, "html.parser")
        found = _login_form(soup)
        if found is None:
            raise LKError("Форма входа личного кабинета не найдена")

        form, username_field, password_field = found
        action = urljoin(str(page.url), form.get("action") or str(page.url))
        if urlparse(action).netloc != urlparse(LOGIN_URL).netloc:
            raise LKError("Форма входа ведёт на неизвестный адрес")

        payload = {}
        for field in _named_inputs(form):
            if field.get("type", "").lower() not in ("submit", "button", "file"):
                payload[field["name"]] = field.get("value", "")
        payload[username_field["name"]] = login
        payload[password_field["name"]] = password

        method = (form.get("method") or "get").lower()
        if method == "post":
            response = await client.post(action, data=payload)
        else:
            response = await client.get(action, params=payload)
        response.raise_for_status()

        token = client.cookies.get(COOKIE_NAME)
        if not token:
            raise LKError("Личный кабинет не выдал сессионную cookie")

        schedule_page = await client.get(SCHEDULE_PAGE_URL)
        schedule_page.raise_for_status()
        schedule_params = _page_schedule_params(schedule_page.text)
        if schedule_params is not None:
            return token, schedule_params[0]
        account_page = await client.get(LOGIN_URL)
        account_page.raise_for_status()
        teacher_name = _account_name(
            response.text, schedule_page.text, account_page.text
        )
        if teacher_name is not None:
            try:
                teacher_id = _teacher_id(schedule_page.text, teacher_name)
            except LKError:
                teachers_page = await client.get(TEACHERS_PAGE_URL)
                teachers_page.raise_for_status()
                teacher_id = _teacher_id(teachers_page.text, teacher_name)
            return token, teacher_id
        raise LKError("Не удалось определить группу или ФИО аккаунта")


async def logout_lk(token: str) -> None:
    async with httpx.AsyncClient(
        cookies={COOKIE_NAME: token}, follow_redirects=True, timeout=30
    ) as client:
        response = await client.get(LOGIN_URL, params={"logout": ""})
        response.raise_for_status()


def _parse_month(value: str) -> int | None:
    normalized = value.lower()[:3]
    return MONTHS.get(normalized)


def _date_intervals(value: str, start: date, end: date) -> list[tuple[date, date]]:
    match = re.search(
        r"(\d{1,2})\s+([а-яё]+)\s*-\s*(\d{1,2})\s+([а-яё]+)",
        value.lower(),
    )
    if match is None:
        return [(start, end)]
    first_day, first_month_name, last_day, last_month_name = match.groups()
    first_month = _parse_month(first_month_name)
    last_month = _parse_month(last_month_name)
    if first_month is None or last_month is None:
        return [(start, end)]

    intervals = []
    for year in range(max(1, start.year - 1), end.year + 2):
        interval_start = date(year, first_month, int(first_day))
        end_year = (last_month, int(last_day)) < (first_month, int(first_day))
        interval_end = date(year + int(end_year), last_month, int(last_day))
        if interval_start <= end and interval_end >= start:
            intervals.append((interval_start, interval_end))
    return intervals


def _teacher_date_intervals(value: str, start: date, end: date) -> list[tuple[date, date]]:
    normalized = value.strip().lower()
    if re.search(r"\d{1,2}\s+[а-яё]+\s*-", normalized):
        return _date_intervals(normalized, start, end)
    match = re.search(r"(\d{1,2})\s+([а-яё]+)", normalized)
    if match is None:
        return [(start, end)]
    day, month_name = match.groups()
    month = _parse_month(month_name)
    if month is None:
        return [(start, end)]
    return [
        (lesson_date, lesson_date)
        for year in range(max(1, start.year - 1), end.year + 2)
        if start <= (lesson_date := date(year, month, int(day))) <= end
    ]


def _time_range(value: str, pair_number: int) -> tuple[str, str]:
    matches = re.findall(r"\d{1,2}:\d{2}", value)
    if len(matches) < 2:
        return PAIR_TIMES[pair_number]
    return tuple(
        f"{int(item[: item.index(':')]):02d}{item[item.index(':') :]}"
        for item in matches[:2]
    )


def _lesson_type_and_subject(value: str) -> tuple[str, str]:
    match = re.search(r"\s*\(([^()]*)\)\s*$", value)
    if match is None:
        return value, ""
    return value[: match.start()].strip(), match.group(1).strip()


def parse_schedule_html(html: str, start: date, end: date) -> list[Lesson]:
    soup = BeautifulSoup(html, "html.parser")
    lessons = []
    for day in soup.select(".schedule-day"):
        day_title = day.select_one(".schedule-day__title")
        weekday = (
            WEEKDAYS.get(day_title.get_text(" ", strip=True).lower())
            if day_title
            else None
        )
        if weekday is None:
            continue
        for pair_number, pair in enumerate(day.select(".pair"), start=1):
            time_element = pair.select_one(".time")
            start_time, end_time = _time_range(
                time_element.get_text(" ", strip=True) if time_element else "",
                pair_number,
            )
            for item in pair.select(".schedule-lesson"):
                subject_element = item.select_one(".bold.small")
                if subject_element is None:
                    continue
                subject, lesson_type = _lesson_type_and_subject(
                    subject_element.get_text(" ", strip=True)
                )
                teacher_element = item.select_one(".teacher")
                dates_element = item.select_one(".schedule-dates")
                intervals = _date_intervals(
                    dates_element.get_text(" ", strip=True) if dates_element else "",
                    start,
                    end,
                )
                rooms = [
                    room.get_text(" ", strip=True)
                    for room in item.select(".schedule-auditory")
                    if room.get_text(" ", strip=True)
                ]
                link_element = item.select_one("a[href]")
                for date_from, date_to in intervals:
                    lessons.append(
                        Lesson(
                            subject=subject,
                            pair=pair_number,
                            start=start_time,
                            end=end_time,
                            teacher=(
                                teacher_element.get_text(" ", strip=True)
                                if teacher_element
                                else ""
                            ),
                            rooms=rooms,
                            type=lesson_type,
                            weekday=weekday,
                            date_from=date_from,
                            date_to=date_to,
                            link=link_element.get("href") if link_element else None,
                        )
                    )
    return expand(lessons, start, end)


def parse_teacher_schedule_html(html: str, start: date, end: date) -> list[Lesson]:
    soup = BeautifulSoup(html, "html.parser")
    rows = soup.select("table.grid tr.grid__row")
    if not rows:
        raise LKError("В ответе отсутствует таблица расписания преподавателя")
    lessons = []
    for pair_number, row in enumerate(rows, start=1):
        if pair_number not in PAIR_TIMES:
            continue
        time_element = row.select_one("th.grid__time")
        start_time, end_time = _time_range(
            time_element.get_text(" ", strip=True) if time_element else "",
            pair_number,
        )
        for cell in row.select("td[data-day-id]"):
            try:
                weekday = int(cell["data-day-id"])
            except (KeyError, TypeError, ValueError):
                continue
            if not 1 <= weekday <= 7:
                continue
            for item in cell.select(".lesson"):
                subject_element = item.select_one(".lesson__subject")
                if subject_element is None:
                    continue
                subject, lesson_type = _lesson_type_and_subject(
                    subject_element.get_text(" ", strip=True)
                )
                date_element = item.select_one(".lesson__date")
                intervals = _teacher_date_intervals(
                    date_element.get_text(" ", strip=True) if date_element else "",
                    start,
                    end,
                )
                if not intervals:
                    continue
                rooms = [
                    room.get_text(" ", strip=True)
                    for room in item.select(".lesson__auditory")
                    if room.get_text(" ", strip=True)
                ]
                groups = [
                    group.get_text(" ", strip=True)
                    for group in item.select(".lesson__group, .lesson__groups")
                    if group.get_text(" ", strip=True)
                ]
                link_element = item.select_one("a[href]")
                for date_from, date_to in intervals:
                    lessons.append(
                        Lesson(
                            subject=subject,
                            pair=pair_number,
                            start=start_time,
                            end=end_time,
                            groups=groups,
                            rooms=rooms,
                            type=lesson_type,
                            weekday=weekday,
                            date_from=date_from,
                            date_to=date_to,
                            link=link_element.get("href") if link_element else None,
                        )
                    )
    return expand(lessons, start, end)


async def get_lk_schedule(
    token: str, start: date, end: date, requested_group: str | None = None
) -> tuple[str, list[Lesson]]:
    async with httpx.AsyncClient(
        cookies={COOKIE_NAME: token}, follow_redirects=True, timeout=30
    ) as client:
        portal = await client.get(SCHEDULE_PAGE_URL)
        portal.raise_for_status()
        if _login_form(BeautifulSoup(portal.text, "html.parser")) is not None:
            raise LKError("Токен личного кабинета недействителен. Подключите аккаунт заново")
        schedule_params = _page_schedule_params(portal.text)
        is_teacher = requested_group is not None and requested_group.isdecimal()
        if is_teacher or schedule_params is None:
            teacher_id = requested_group if is_teacher else None
            if teacher_id is None:
                account_page = await client.get(LOGIN_URL)
                account_page.raise_for_status()
                teacher_name = _account_name(portal.text, account_page.text)
                if teacher_name is None:
                    raise LKError(
                        "Не удалось определить расписание в личном кабинете. Проверьте токен аккаунта"
                    )
                try:
                    teacher_id = _teacher_id(portal.text, teacher_name)
                except LKError:
                    teachers_page = await client.get(TEACHERS_PAGE_URL)
                    teachers_page.raise_for_status()
                    teacher_id = _teacher_id(teachers_page.text, teacher_name)
            schedule = await client.get(
                TEACHER_HTML_URL,
                params={"id": teacher_id},
                headers={"Referer": TEACHERS_PAGE_URL},
            )
            schedule.raise_for_status()
            return teacher_id, parse_teacher_schedule_html(schedule.text, start, end)
        group, schedule_token = schedule_params

    async with httpx.AsyncClient(follow_redirects=True, timeout=30) as schedule_client:
        schedule = await schedule_client.get(
            GROUP_HTML_URL,
            params={"group": group, "token": schedule_token},
            headers={"Referer": SCHEDULE_PAGE_URL},
        )
        schedule.raise_for_status()
        if "schedule-day" not in schedule.text:
            raise LKError("Не удалось получить расписание для личного кабинета")
        return group, parse_schedule_html(schedule.text, start, end)
