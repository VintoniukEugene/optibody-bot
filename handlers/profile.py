from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from utils.states import Profile
import database.requests as rq
from utils.formulas import calculate_bmi, get_bmi_category, calculate_calories
from keyboards.reply import main_menu, cancel_kb

profile_router = Router()


#ЛОГІКА СКАСУВАННЯ
@profile_router.message(F.text == "Скасувати ❌")
async def cmd_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Дію скасовано. Повертаємось у головне меню.", reply_markup=main_menu)


#ВІДОБРАЖЕННЯ ПРОФІЛЮ
@profile_router.message(F.text == "Мій профіль")
async def show_profile(message: types.Message, state: FSMContext):
    user = await rq.get_user(message.from_user.id)

    if user and user.weight and user.activity_level:
        bmi = calculate_bmi(user.weight, user.height)
        category = get_bmi_category(bmi)
        # Розрахунок з урахуванням активності
        calories = calculate_calories(user.weight, user.height, user.age, user.gender, user.activity_level)

        text = (f"👤 *Твій профіль:*\n\n"
                f"• Ім'я: {user.name}\n"
                f"• Стать: {user.gender}\n"
                f"• Вік: {user.age}\n"
                f"• Зріст: {user.height} см\n"
                f"• Вага: {user.weight} кг\n"
                f"• Рівень активності: {user.activity_level}\n\n"
                f"📈 *Показники:*\n"
                f"• ІМТ: {bmi} ({category})\n"
                f"• Денна норма: *{calories} ккал*")

        kb = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔄 Оновити дані", callback_data="re_register")]
        ])
        await message.answer(text, reply_markup=kb, parse_mode="Markdown")
    else:
        await start_survey(message, state)


#ОБРОБКА КНОПКИ "ОНОВИТИ ДАНІ"
@profile_router.callback_query(F.data == "re_register")
async def re_register_callback(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.delete()
    await start_survey(callback.message, state)


#ПОЧАТОК АНКЕТУВАННЯ (FSM)
async def start_survey(message: types.Message, state: FSMContext):
    gender_kb = types.ReplyKeyboardMarkup(keyboard=[
        [types.KeyboardButton(text="Чоловік"), types.KeyboardButton(text="Жінка")],
        [types.KeyboardButton(text="Скасувати ❌")]
    ], resize_keyboard=True)

    await message.answer("Розпочнемо налаштування. Оберіть вашу стать:", reply_markup=gender_kb)
    await state.set_state(Profile.gender)


@profile_router.message(Profile.gender)
async def process_gender(message: types.Message, state: FSMContext):
    if message.text not in ["Чоловік", "Жінка"]:
        return await message.answer("Використовуйте кнопки для вибору статі.")
    await state.update_data(gender=message.text)
    await message.answer("Скільки вам повних років?", reply_markup=cancel_kb)
    await state.set_state(Profile.age)


@profile_router.message(Profile.age)
async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("Введіть число.")

    age = int(message.text)
    if not (10 <= age <= 100):  # Ліміт: 10-100 років
        return await message.answer("Будь ласка, вкажіть реальний вік (від 10 до 100 років).")

    await state.update_data(age=age)
    await message.answer("Який ваш зріст у см?", reply_markup=cancel_kb)
    await state.set_state(Profile.height)


@profile_router.message(Profile.height)
async def process_height(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("Введіть число.")

    height = int(message.text)
    if not (100 <= height <= 250):  # Ліміт: 100-250 см
        return await message.answer("Зріст має бути в межах від 100 до 250 см.")

    await state.update_data(height=height)
    await message.answer("Яка ваша вага у кг?", reply_markup=cancel_kb)
    await state.set_state(Profile.weight)


@profile_router.message(Profile.weight)
async def process_weight(message: types.Message, state: FSMContext):
    weight_str = message.text.replace(',', '.')
    try:
        weight = float(weight_str)
    except ValueError:
        return await message.answer("Введіть число.")

    if not (30 <= weight <= 300):  # Ліміт: 30-300 кг
        return await message.answer("Вага має бути в межах від 30 до 300 кг.")

    await state.update_data(weight=weight)

    activity_description = (
        "📊 *Оберіть ваш рівень фізичної активності:*\n\n"
        "🔹 *Сидячий:* Офісна робота, мінімум руху.\n"
        "🔹 *Легкий:* Пробіжки або гімнастика 1–3 рази на тиждень.\n"
        "🔹 *Середній:* Активні тренування 3–5 разів на тиждень.\n"
        "🔹 *Високий:* Інтенсивні навантаження майже щодня.\n"
        "🔹 *Дуже високий:* Професійний спорт або важка фізична праця."
    )

    activity_kb = types.ReplyKeyboardMarkup(keyboard=[
        [types.KeyboardButton(text="Сидячий"), types.KeyboardButton(text="Легкий")],
        [types.KeyboardButton(text="Середній"), types.KeyboardButton(text="Високий")],
        [types.KeyboardButton(text="Дуже високий")],
        [types.KeyboardButton(text="Скасувати ❌")]
    ], resize_keyboard=True)

    await message.answer(activity_description, reply_markup=activity_kb, parse_mode="Markdown")
    await state.set_state(Profile.activity)


@profile_router.message(Profile.activity)
async def process_activity(message: types.Message, state: FSMContext):
    levels = {
        "Сидячий": 1.2,
        "Легкий": 1.375,
        "Середній": 1.55,
        "Високий": 1.725,
        "Дуже високий": 1.9
    }

    if message.text not in levels:
        return await message.answer("Будь ласка, оберіть варіант за допомогою кнопок.")

    coeff = levels[message.text]
    await state.update_data(activity_level=coeff)

    data = await state.get_data()
    await rq.update_user_profile(message.from_user.id, data)

    bmi = calculate_bmi(data['weight'], data['height'])
    category = get_bmi_category(bmi)
    calories = calculate_calories(data['weight'], data['height'], data['age'], data['gender'], coeff)

    await state.clear()
    await message.answer(
        f"✅ *Профіль налаштовано!*\n\n"
        f"Твій ІМТ: *{bmi}* ({category})\n"
        f"Денна норма: *{calories}* ккал",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )