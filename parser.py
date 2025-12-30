import re
from datetime import date, timedelta
from typing import Optional

WORD_TO_HOUR = {
    "часу": 1,
    "двух": 2,
    "трех": 3,
    "четырех": 4,
    "пяти": 5,
    "шести": 6,
    "семи": 7,
    "восьми": 8,
    "девяти": 9,
    "десяти": 10,
    "одиннадцати": 11,
    "двенадцати": 12,
}

def is_candidate(text: str) -> bool:
    return bool(text and text.strip().lower().startswith("буду"))

def parse_date(text: str) -> date:
    text = text.lower()

    if "сегодня" in text:
        return date.today()

    if "завтра" in text:
        return date.today() + timedelta(days=1)

    match = re.search(r"(\d{1,2})\.(\d{1,2})", text)
    if match:
        day, month = map(int, match.groups())
        return date(date.today().year, month, day)

    return date.today()

def parse_hour(token: str) -> Optional[int]:

    token = token.lower().strip()

    if ":" in token:
        return int(token.split(":")[0])

    token = re.sub(r"[^\w]", "", token)

    if token.isdigit():
        return int(token)

    return WORD_TO_HOUR.get(token)

def parse_time(text: str):
    match = re.search(r"с\s+([^\s]+)\s+до\s+([^\s]+)", text.lower())
    if not match:
        return None, None

    start_raw, end_raw = match.groups()
    return parse_hour(start_raw), parse_hour(end_raw)

def parse_message(text: str):
    if not is_candidate(text):
        return None

    event_date = parse_date(text)
    start, end = parse_time(text)

    if start is None or end is None:
        return None

    return event_date, start, end

