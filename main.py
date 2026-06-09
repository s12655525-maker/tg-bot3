import asyncio
import random
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import ReplyKeyboardBuilder

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Токен бота (замените на ваш)
BOT_TOKEN = "твой токен"

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Состояния для FSM
class GameStates(StatesGroup):
    waiting_for_guess = State()

# Хранилище данных игры
user_games = {}

# Главная клавиатура
def get_main_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.add(types.KeyboardButton(text="🎮 Играть"))
    builder.add(types.KeyboardButton(text="ℹ️ Правила"))
    builder.add(types.KeyboardButton(text="🏆 Статистика"))
    return builder.adjust(2, 1).as_markup(resize_keyboard=True)

# Клавиатура во время игры
def get_game_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.add(types.KeyboardButton(text="❌ Завершить игру"))
    return builder.as_markup(resize_keyboard=True)

# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    user_games[user_id] = None  # Инициализируем данные пользователя

    await message.answer(
        f"""Привет, {message.from_user.first_name}! 👋

Я — бот игры «Угадай число».
Загадываю число от 1 до 100, а ты пытаешься его угадать!

Выбери действие:""",
        reply_markup=get_main_keyboard()
    )

# Обработка кнопки «Правила»
@dp.message(F.text == "ℹ️ Правила")
async def show_rules(message: types.Message):
    rules_text = """
📜 **Правила игры «Угадай число»:**

1. Бот загадывает целое число от 1 до 100.
2. Ты вводишь своё предположение.
3. Бот отвечает:
   • «Моё число **больше**» — если твоё число меньше загаданного;
   • «Моё число **меньше**» — если твоё число больше загаданного;
   • «**Угадал!** 🎉» — если число совпало.
4. После победы можно сыграть ещё раз!

Удачи! 🍀
    """
    await message.answer(rules_text, parse_mode="Markdown")

# Обработка кнопки «Играть»
@dp.message(F.text == "🎮 Играть")
async def start_game(message: types.Message, state: FSMContext):
    user_id = message.from_user.id

    # Загадываем число
    secret_number = random.randint(1, 100)
    user_games[user_id] = {
        "number": secret_number,
        "attempts": 0
    }

    await state.set_state(GameStates.waiting_for_guess)
    await message.answer(
        "Я загадал число от 1 до 100! Попробуй угадать:",
        reply_markup=get_game_keyboard()
    )

# Обработка ввода числа во время игры
@dp.message(GameStates.waiting_for_guess, F.text.isdigit())
async def process_guess(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    guess = int(message.text)
    game_data = user_games.get(user_id)

    if not game_data:
        await message.answer("Сначала начни игру! Нажми «🎮 Играть».", reply_markup=get_main_keyboard())
        await state.clear()
        return

    secret_number = game_data["number"]
    game_data["attempts"] += 1
    attempts = game_data["attempts"]

    if guess < secret_number:
        await message.answer(f"""Моё число больше!
Попыток: {attempts}""")
    elif guess > secret_number:
        await message.answer(f"""Моё число меньше!
Попыток: {attempts}""")
    else:
        await message.answer(
            f"""Угадал! 🎉
Загаданное число: {secret_number}
Всего попыток: {attempts}

Хочешь сыграть ещё раз?""",
            reply_markup=get_main_keyboard()
        )
        await state.clear()  # Завершаем состояние

# Обработка неверного ввода во время игры
@dp.message(GameStates.waiting_for_guess)
async def invalid_input(message: types.Message):
    await message.answer("Введи целое число от 1 до 100!")

# Обработка кнопки «Завершить игру»
@dp.message(F.text == "❌ Завершить игру")
async def end_game(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if user_id in user_games:
        user_games[user_id] = None
    await message.answer("Игра завершена. Хочешь сыграть ещё?", reply_markup=get_main_keyboard())
    await state.clear()

# Обработка кнопки «Статистика»
@dp.message(F.text == "🏆 Статистика")
async def show_stats(message: types.Message):
    user_id = message.from_user.id
    game_data = user_games.get(user_id)

    if game_data and game_data.get("attempts", 0) > 0:
        stats_text = f"""📊 **Твоя статистика:**

Текущее число попыток: {game_data['attempts']}
Загаданное число: {'неизвестно' if game_data['number'] else 'не загадано'}"""
    else:
        stats_text = "📊 У тебя пока нет активных игр."

    await message.answer(stats_text, parse_mode="Markdown")

# Запуск бота
async def main():
    print("Бот «Угадай число» запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())