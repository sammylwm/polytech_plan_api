import argparse
import json
from datetime import date, timedelta

import httpx

from polytech_api.parser.lk import TEACHER_HTML_URL, parse_teacher_schedule_html

TEACHER_ID = "1659"


def fetch_teacher_schedule(teacher_id: str) -> str:
    response = httpx.get(
        TEACHER_HTML_URL,
        params={"id": teacher_id},
        headers={"Referer": "https://ysturasp.ru/schedule/dmami/teachers"},
        follow_redirects=True,
        timeout=30,
    )
    response.raise_for_status()
    return response.text


def parse_requested_days(values: list[str]) -> list[date]:
    today = date.today()
    requested: list[date] = []
    for value in values:
        normalized = value.casefold()
        if normalized == "today":
            requested.append(today)
        elif normalized == "tomorrow":
            requested.append(today + timedelta(days=1))
        else:
            requested.append(date.fromisoformat(value))
    return requested


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--teacher", default=TEACHER_ID)
    parser.add_argument(
        "--days",
        nargs="+",
        default=["today", "tomorrow"],
        metavar="ДЕНЬ",
        help="today, tomorrow или дата в формате YYYY-MM-DD",
    )
    args = parser.parse_args()
    requested_dates = parse_requested_days(args.days)
    html = fetch_teacher_schedule(args.teacher)
    lessons = parse_teacher_schedule_html(
        html,
        min(requested_dates),
        max(requested_dates),
    )
    requested_date_set = set(requested_dates)
    response = {
        "lessons": [
            lesson.model_dump(mode="json")
            for lesson in lessons
            if lesson.date in requested_date_set
        ],
        "deadlines": [],
    }
    print(json.dumps(response, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
