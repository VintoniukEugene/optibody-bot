import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TOKEN
from database.models import async_main
from handlers.health_diary import diary_router

from handlers.start import start_router
from handlers.profile import profile_router
from handlers.workout import workout_router
from handlers.settings import settings_router


async def main():
    # Створюємо таблиці в базі при запуску
    await async_main()

    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    # ВАЖЛИВО: підключаємо всі роутери
    dp.include_router(start_router)
    dp.include_router(profile_router)
    dp.include_router(diary_router)
    dp.include_router(workout_router)
    dp.include_router(settings_router)

    logging.basicConfig(level=logging.INFO)
    print("OptiBody активований та готовий до роботи!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот вимкнений")