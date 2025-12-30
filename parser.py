import re
from datetime import date, timedelta


def parse_message(text: str):
    """
    Возвращает:
    (event_date, start_hour, start_minute, end_hour, end_minute)
    или None
    """

    text = text.lower()

    if "буду" not in text:
        return None

    today = date.today()

    # -------- дата --------
    if "сегодня" in text:
        event_date = today
    elif "завтра" in text:
        event_date = today + timedelta(days=1)
    else:
        m = re.search(r"(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?", text)
        if not m:
            return None

        day, month, year = m.groups()
        year = int(year) if year else today.year
        event_date = date(year, int(month), int(day))

    # -------- время --------
    times = re.findall(r"(\d{1,2})(?::(\d{2}))?", text)
    if len(times) < 2:
        return None

    sh = int(times[0][0])
    sm = int(times[0][1]) if times[0][1] else 0
    eh = int(times[1][0])
    em = int(times[1][1]) if times[1][1] else 0

    if sm not in (0, 30) or em not in (0, 30):
        return None

    return event_date, sh, sm, eh, em

