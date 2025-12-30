import asyncio
from datetime import date, timedelta

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    BotCommand,
)
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommandScopeAllPrivateChats

from config import (
    BOT_TOKEN,
    TARGET_CHAT_ID,
    TARGET_TOPIC_ID,
    TIMEZONE,
    GOOGLE_CALENDAR_ID,
)
from parser import parse_message
from calendar_client import create_event


# ================= FSM =================
class DutyForm(StatesGroup):
    choosing_date = State()
    choosing_start_hour = State()
    choosing_start_minute = State()
    choosing_end_hour = State()
    choosing_end_minute = State()
    confirm = State()


# ================= INIT =================
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# ================= KEYBOARDS =================
def add_button():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Добавить дежурство", callback_data="add_duty")]
        ]
    )


def date_keyboard(days: int = 7):
    today = date.today()
    keyboard = []

    for i in range(days):
        d = today + timedelta(days=i)
        keyboard.append(
            [InlineKeyboardButton(text=d.strftime("%d.%m.%Y"), callback_data=f"date_{d}")]
        )

    keyboard.append([InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def hours_keyboard(prefix: str):
    keyboard, row = [], []

    for h in range(24):
        row.append(
            InlineKeyboardButton(text=f"{h}:00", callback_data=f"{prefix}_{h}")
        )
        if len(row) == 4:
            keyboard.append(row)
            row = []

    if row:
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def minutes_keyboard(prefix: str):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=":00", callback_data=f"{prefix}_0"),
                InlineKeyboardButton(text=":30", callback_data=f"{prefix}_30"),
            ],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
        ]
    )


# ================= COMMANDS =================
@dp.message(Command("start"))
async def cmd_start(message: Message):
    if message.chat.type != "private":
        return

    await message.answer(
        "Привет! Я бот дежурств 👋\n\n"
        "Ты можешь:\n"
        "• нажать «➕ Добавить дежурство»\n"
        "• или написать сообщение в формате «буду …»",
        reply_markup=add_button(),
    )


@dp.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return

    await message.answer("📅 Выбери дату дежурства:", reply_markup=date_keyboard())
    await state.set_state(DutyForm.choosing_date)


# ================= ADD FLOW =================
@dp.callback_query(lambda c: c.data == "add_duty")
async def add_duty(call: CallbackQuery, state: FSMContext):
    await call.message.answer("📅 Выбери дату дежурства:", reply_markup=date_keyboard())
    await state.set_state(DutyForm.choosing_date)


@dp.callback_query(DutyForm.choosing_date)
async def choose_date(call: CallbackQuery, state: FSMContext):
    if call.data == "cancel":
        await state.clear()
        await call.message.edit_text("❌ Отменено")
        return

    chosen_date = date.fromisoformat(call.data.split("_")[1])
    await state.update_data(date=chosen_date)
    await call.message.edit_text(
        "⏰ Выбери час начала:", reply_markup=hours_keyboard("start")
    )
    await state.set_state(DutyForm.choosing_start_hour)


@dp.callback_query(DutyForm.choosing_start_hour)
async def choose_start_hour(call: CallbackQuery, state: FSMContext):
    if call.data == "cancel":
        await state.clear()
        await call.message.edit_text("❌ Отменено")
        return

    await state.update_data(start_hour=int(call.data.split("_")[1]))
    await call.message.edit_text(
        "⏰ Выбери минуты начала:", reply_markup=minutes_keyboard("start")
    )
    await state.set_state(DutyForm.choosing_start_minute)


@dp.callback_query(DutyForm.choosing_start_minute)
async def choose_start_minute(call: CallbackQuery, state: FSMContext):
    if call.data == "cancel":
        await state.clear()
        await call.message.edit_text("❌ Отменено")
        return

    await state.update_data(start_minute=int(call.data.split("_")[1]))
    await call.message.edit_text(
        "⏰ Выбери час окончания:", reply_markup=hours_keyboard("end")
    )
    await state.set_state(DutyForm.choosing_end_hour)


@dp.callback_query(DutyForm.choosing_end_hour)
async def choose_end_hour(call: CallbackQuery, state: FSMContext):
    if call.data == "cancel":
        await state.clear()
        await call.message.edit_text("❌ Отменено")
        return

    await state.update_data(end_hour=int(call.data.split("_")[1]))
    await call.message.edit_text(
        "⏰ Выбери минуты окончания:", reply_markup=minutes_keyboard("end")
    )
    await state.set_state(DutyForm.choosing_end_minute)


@dp.callback_query(DutyForm.choosing_end_minute)
async def choose_end_minute(call: CallbackQuery, state: FSMContext):
    if call.data == "cancel":
        await state.clear()
        await call.message.edit_text("❌ Отменено")
        return

    await state.update_data(end_minute=int(call.data.split("_")[1]))
    data = await state.get_data()

    await call.message.edit_text(
        "Подтвердить?\n\n"
        f"📅 {data['date']}\n"
        f"⏰ {data['start_hour']}:{data['start_minute']:02d} — "
        f"{data['end_hour']}:{data['end_minute']:02d}",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="✅ Да", callback_data="confirm")],
                [InlineKeyboardButton(text="❌ Нет", callback_data="cancel")],
            ]
        ),
    )
    await state.set_state(DutyForm.confirm)


@dp.callback_query(DutyForm.confirm)
async def confirm(call: CallbackQuery, state: FSMContext):
    if call.data == "cancel":
        await state.clear()
        await call.message.edit_text("❌ Отменено")
        return

    data = await state.get_data()
    username = call.from_user.username or call.from_user.full_name

    create_event(
        data["date"],
        data["start_hour"],
        data["end_hour"],
        username,
        TIMEZONE,
        GOOGLE_CALENDAR_ID,
        start_minute=data["start_minute"],
        end_minute=data["end_minute"],
    )

    await bot.send_message(
        chat_id=TARGET_CHAT_ID,
        text=(
            f"@{username} будет на горке {data['date']} "
            f"с {data['start_hour']}:{data['start_minute']:02d} "
            f"до {data['end_hour']}:{data['end_minute']:02d}"
        ),
        message_thread_id=TARGET_TOPIC_ID,
    )

    await call.message.edit_text(
        "✅ Дежурство добавлено в календарь\n\n"
        f"📅 {data['date']}\n"
        f"⏰ {data['start_hour']}:{data['start_minute']:02d} — "
        f"{data['end_hour']}:{data['end_minute']:02d}"
    )

    await state.clear()


# ================= TEXT INPUT (PRIVATE ONLY) =================
@dp.message()
async def handle_text(message: Message):
    if message.chat.type != "private" or not message.text:
        return

    parsed = parse_message(message.text)
    if not parsed:
        return

    event_date, sh, sm, eh, em = parsed
    username = message.from_user.username or message.from_user.full_name

    create_event(
        event_date,
        sh,
        eh,
        username,
        TIMEZONE,
        GOOGLE_CALENDAR_ID,
        start_minute=sm,
        end_minute=em,
    )

    await bot.send_message(
        chat_id=TARGET_CHAT_ID,
        text=f"@{username} будет на горке {event_date} с {sh}:{sm:02d} до {eh}:{em:02d}",
        message_thread_id=TARGET_TOPIC_ID,
    )

    await message.reply(
        "✅ Дежурство добавлено в календарь\n\n"
        f"📅 {event_date}\n"
        f"⏰ {sh}:{sm:02d} — {eh}:{em:02d}"
    )


# ================= MAIN =================
async def main():
    await bot.set_my_commands(
        [BotCommand(command="add", description="Добавить дежурство")],
        scope=BotCommandScopeAllPrivateChats()
    )
    print("🤖 Bot started (private-only)")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

