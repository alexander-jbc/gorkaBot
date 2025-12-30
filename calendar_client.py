from datetime import datetime, timedelta
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle
import os
import pytz
import random

SCOPES = ["https://www.googleapis.com/auth/calendar"]

def get_service():
    creds = None
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            "credentials.json", SCOPES
        )
        creds = flow.run_local_server(port=0)
        with open("token.pickle", "wb") as f:
            pickle.dump(creds, f)

    return build("calendar", "v3", credentials=creds)

def create_event(date_, start_hour, end_hour, username, timezone, calendar_id):
    tz = pytz.timezone(timezone)
    service = get_service()

    start_dt = tz.localize(
        datetime.combine(date_, datetime.min.time()) + timedelta(hours=start_hour)
    )
    end_dt = tz.localize(
        datetime.combine(date_, datetime.min.time()) + timedelta(hours=end_hour)
    )

    if end_hour <= start_hour:
        end_dt += timedelta(days=1)

    event = {
        "summary": "Дежурство",
        "description": f"Пользователь: @{username}",
        "colorId": random.choice([str(i) for i in range(1, 12)]),
        "start": {"dateTime": start_dt.isoformat()},
        "end": {"dateTime": end_dt.isoformat()},
    }

    service.events().insert(calendarId=calendar_id, body=event).execute()



