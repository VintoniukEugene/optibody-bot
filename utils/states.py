from aiogram.fsm.state import StatesGroup, State

class Profile(StatesGroup):
    gender = State()
    age = State()
    height = State()
    weight = State()
    activity = State()

class FoodDiary(StatesGroup):
    waiting_for_product_name = State() # Користувач пише назву
    waiting_for_weight = State()       # Користувач пише вагу
    manual_calories = State()          # Резервний варіант, якщо продукту немає

class Workout(StatesGroup):
    waiting_for_category = State()
    waiting_for_difficulty = State()

class SettingsState(StatesGroup):
    waiting_for_name = State()