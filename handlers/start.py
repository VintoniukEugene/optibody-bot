from aiogram import Router, types
from aiogram.filters import CommandStart
import database.requests as rq
from keyboards.reply import main_menu

start_router = Router()


@start_router.message(CommandStart())
async def cmd_start(message: types.Message):
    # Зберігаємо користувача в базу (якщо його там нема)
    await rq.set_user(message.from_user.id, message.from_user.first_name)

    await message.answer(
        f"Вітаю в OptiBody, {message.from_user.first_name}! 👋\n\n"
        "Я допоможу тобі стежити за здоров'ям, розраховувати калорії та підбирати тренування.\n"
        "Для початку рекомендую заповнити дані у профілі.",
        reply_markup=main_menu
    )