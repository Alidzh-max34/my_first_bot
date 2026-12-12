import asyncio
import html
import json
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from dotenv import load_dotenv
from aiogram.client.session.aiohttp import AiohttpSession


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

# Все пути строятся относительно bot.py. Поэтому проект работает даже в том
# случае, если он запущен из другой папки.
BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
DATA_FILE = BASE_DIR / "users_data.json"


def get_token() -> str:
    """Загрузить токен из расположенного рядом файла .env."""
    if not ENV_FILE.is_file():
        raise RuntimeError(
            "Не найден файл .env.\n"
            f"Он должен находиться здесь: {ENV_FILE}"
        )

    load_dotenv(dotenv_path=ENV_FILE, override=True, encoding="utf-8")
    token = (os.getenv("TOKEN") or "").strip()

    if not token or token == "PASTE_TOKEN_HERE":
        raise RuntimeError(
            "TOKEN не заполнен.\n"
            f"Откройте файл {ENV_FILE.name} и замените PASTE_TOKEN_HERE "
            "на токен, полученный у @BotFather.\n"
            "Правильный вид строки: TOKEN=1234567890:AA..."
        )

    if ":" not in token or not token.split(":", 1)[0].isdigit():
        raise RuntimeError(
            "TOKEN загружен, но имеет неправильный формат.\n"
            "Скопируйте токен заново у @BotFather. Не добавляйте пробелы "
            "или слово bot."
        )

    return token


TOKEN = get_token()
session = AiohttpSession(proxy="http://proxy.server:3128")
bot = Bot(token=TOKEN)
dp = Dispatcher()


class Survey(StatesGroup):
    favorite_game = State()
    city = State()


def load_data() -> dict:
    if not DATA_FILE.exists():
        return {}

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            loaded = json.load(file)
            return loaded if isinstance(loaded, dict) else {}
    except (json.JSONDecodeError, OSError):
        logging.exception("Не удалось прочитать users_data.json")
        return {}


def save_user_data(user_id: int, game: str, city: str) -> None:
    data = load_data()
    data[str(user_id)] = {
        "favorite_game": game,
        "city": city,
    }

    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def get_main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Сохранить данные",
                    callback_data="save_data",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Мой профиль",
                    callback_data="my_profile",
                ),
                InlineKeyboardButton(
                    text="Помощь",
                    callback_data="help",
                ),
            ],
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Привет! Выбери действие в меню ниже:",
        reply_markup=get_main_keyboard(),
    )


@dp.callback_query(F.data == "save_data")
async def start_survey(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.answer("Какая твоя любимая игра?")
    await state.set_state(Survey.favorite_game)


@dp.message(Survey.favorite_game, F.text)
async def process_game(message: types.Message, state: FSMContext) -> None:
    await state.update_data(favorite_game=message.text.strip())
    await message.answer("Где живёшь?")
    await state.set_state(Survey.city)


@dp.message(Survey.city, F.text)
async def process_city(message: types.Message, state: FSMContext) -> None:
    user_data = await state.get_data()
    favorite_game = user_data.get("favorite_game", "Не указано")
    city = message.text.strip()

    save_user_data(
        user_id=message.from_user.id,
        game=favorite_game,
        city=city,
    )

    await state.clear()
    await message.answer(
        "✅ Данные успешно сохранены!",
        reply_markup=get_main_keyboard(),
    )


@dp.message(Survey.favorite_game)
@dp.message(Survey.city)
async def process_invalid_input(message: types.Message) -> None:
    await message.answer("Пожалуйста, отправь ответ обычным текстом.")


@dp.callback_query(F.data == "my_profile")
async def show_profile(callback: types.CallbackQuery) -> None:
    await callback.answer()
    data = load_data()
    user_id = str(callback.from_user.id)

    if user_id in data:
        profile = data[user_id]
        safe_game = html.escape(
            str(profile.get("favorite_game", "Не указано"))
        )
        safe_city = html.escape(str(profile.get("city", "Не указан")))
        text = (
            f"<b>Ваш профиль (ID: {user_id}):</b>\n"
            f"🎮 Любимая игра: {safe_game}\n"
            f"🏙 Город: {safe_city}"
        )
    else:
        text = (
            "Ваш профиль пока пуст. Нажмите «Сохранить данные», "
            "чтобы заполнить анкету."
        )

    if callback.message:
        await callback.message.answer(text, parse_mode="HTML")


@dp.callback_query(F.data == "help")
async def show_help(callback: types.CallbackQuery) -> None:
    await callback.answer()
    text = (
        "<b>Справка по боту:</b>\n"
        "• <b>Сохранить данные</b> — пройти короткий опрос.\n"
        "• <b>Мой профиль</b> — посмотреть сохранённую информацию.\n"
        "• <b>/start</b> — вернуться в главное меню."
    )

    if callback.message:
        await callback.message.answer(text, parse_mode="HTML")


async def main() -> None:
    logging.info("Настройки загружены. Запускаю бота...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Бот остановлен пользователем")
