import random
from datetime import datetime, timedelta
import pytz

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle
import os
from googleapiclient.discovery import build
import hashlib

SCOPES = ['https://www.googleapis.com/auth/calendar']

TOKEN_FILE = 'token.pickle'
CREDENTIALS_FILE = 'credentials.json'

COLOR_IDS = [str(i) for i in range(1, 12)]  # 11 цветов


def get_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)

    service = build('calendar', 'v3', credentials=creds)
    return service


def color_from_username(username: str) -> str:
    """Фиксированный цвет для пользователя"""
    hash_int = int(hashlib.md5(username.encode()).hexdigest(), 16)
    return str((hash_int % 11) + 1)


def create_event(date_: datetime.date,
                 start_hour: int,
                 end_hour: int,
                 username: str,
                 timezone: str,
                 calendar_id: str,
                 start_minute: int = 0,
                 end_minute: int = 0):

    tz = pytz.timezone(timezone)
    service = get_service()

    start_dt = tz.localize(datetime.combine(date_, datetime.min.time()) +
                           timedelta(hours=start_hour, minutes=start_minute))
    end_dt = tz.localize(datetime.combine(date_, datetime.min.time()) +
                         timedelta(hours=end_hour, minutes=end_minute))

    if end_dt <= start_dt:
        end_dt += timedelta(days=1)

    event = {
        "summary": "Дежурство",
        "description": f"Пользователь: @{username}",
        "colorId": color_from_username(username),
        "start": {"dateTime": start_dt.isoformat()},
        "end": {"dateTime": end_dt.isoformat()},
    }

    service.events().insert(calendarId=calendar_id, body=event).execute()
    return start_dt, end_dt

