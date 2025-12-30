import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import Message

from config import BOT_TOKEN, SOURCE_CHAT_ID, TARGET_CHAT_ID, TIMEZONE, GOOGLE_CALENDAR_ID
from parser import parse_message
from calendar_client import create_event

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message()
async def handler(message: Message):
    if message.chat.id != SOURCE_CHAT_ID:
        return

    if not message.text:
        return

    parsed = parse_message(message.text)
    if not parsed:
        return

    event_date, start, end = parsed
    username = message.from_user.username or message.from_user.full_name

    create_event(
        event_date,
        start,
        end,
        username,
        TIMEZONE,
        GOOGLE_CALENDAR_ID
    )

    await bot.forward_message(
        chat_id=TARGET_CHAT_ID,
        from_chat_id=message.chat.id,
        message_id=message.message_id
    )

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

