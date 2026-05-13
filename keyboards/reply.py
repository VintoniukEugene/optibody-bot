from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# Головне меню
main_menu = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Мій профіль")],
    [KeyboardButton(text="Щоденник харчування"), KeyboardButton(text="Тренування")],
    [KeyboardButton(text="Налаштування")]
], resize_keyboard=True)

# Кнопка для виходу з будь-якого стану
cancel_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Скасувати ❌")]
], resize_keyboard=True)