from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from utils.states import FoodDiary
import database.requests as rq
from keyboards.reply import main_menu, cancel_kb
from keyboards.inline import get_edit_logs_keyboard
from utils.formulas import calculate_calories

diary_router = Router()


#СКАСУВАННЯ
@diary_router.message(F.text == "Скасувати ❌")
async def cmd_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Дію скасовано.", reply_markup=main_menu)


#ГОЛОВНИЙ ЕКРАН
@diary_router.message(F.text == "Щоденник харчування")
async def start_diary(message: types.Message, state: FSMContext):
    user = await rq.get_user(message.from_user.id)
    if not user or not user.activity_level:
        return await message.answer("Спочатку заповніть профіль!")

    consumed = await rq.get_today_calories(message.from_user.id)
    burned = await rq.get_today_burned(message.from_user.id)
    norm = calculate_calories(user.weight, user.height, user.age, user.gender, user.activity_level)

    net_calories = consumed - burned
    remaining = norm - net_calories

    summary = (f"📊 *Звіт за сьогодні:*\n"
               f"━━━━━━━━━━━━━━━\n"
               f"🍎 Спожито: `{consumed}` ккал\n"
               f"🔥 Спалено: `{burned}` ккал\n"
               f"⚖️ Чистий підсумок: `{net_calories}` ккал\n"
               f"━━━━━━━━━━━━━━━\n"
               f"🎯 Норма: *{norm}* ккал\n")

    if remaining > 0:
        summary += f"✅ Можна ще: *{remaining}* ккал"
    else:
        summary += f"⚠️ Перевищення: *{abs(remaining)}* ккал"

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="✏️ Редагувати записи", callback_data="manage_logs")]
    ])

    await message.answer(summary, parse_mode="Markdown")
    await message.answer("Введіть назву продукту (сирого):", reply_markup=cancel_kb)
    await message.answer("Або видаліть старі записи:", reply_markup=kb)
    await state.set_state(FoodDiary.waiting_for_product_name)


#ПОШУК ТА ДОДАВАННЯ
@diary_router.message(FoodDiary.waiting_for_product_name)
async def process_food_search(message: types.Message, state: FSMContext):
    print(f"Шукаю продукт: {message.text}")
    product = await rq.get_product_by_name(message.text)

    if product:
        await state.update_data(product_name=product.name, cal_100g=product.calories_per_100g)
        await message.answer(f"Знайдено: *{product.name}* ({product.calories_per_100g} ккал/100г).\n"
                             f"Вкажіть вагу в грамах:", parse_mode="Markdown")
        await state.set_state(FoodDiary.waiting_for_weight)
    else:
        await state.update_data(food_name=message.text)
        await message.answer(f"Продукту '{message.text}' немає в базі.\n"
                             f"Введіть кількість калорій для цієї порції вручну:")
        await state.set_state(FoodDiary.manual_calories)


@diary_router.message(FoodDiary.waiting_for_weight)
async def process_weight(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("Введіть число (грами).")

    weight = int(message.text)
    if weight <= 0 or weight > 5000:
        return await message.answer("Введіть адекватну вагу (1-5000г).")

    data = await state.get_data()
    total_cal = int((weight * data['cal_100g']) / 100)

    await rq.add_food_log(message.from_user.id, data['product_name'], total_cal)
    await state.clear()
    await message.answer(f"✅ Додано: {data['product_name']} ({weight}г) — {total_cal} ккал",
                         reply_markup=main_menu)


@diary_router.message(FoodDiary.manual_calories)
async def process_manual_cal(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("Введіть число калорій.")

    cal = int(message.text)
    if cal <= 0 or cal > 5000:
        return await message.answer("Введіть число від 1 до 5000.")

    data = await state.get_data()
    await rq.add_food_log(message.from_user.id, data['food_name'], cal)
    await state.clear()
    await message.answer(f"✅ Записано вручну: {data['food_name']}", reply_markup=main_menu)


#ВИДАЛЕННЯ
@diary_router.callback_query(F.data == "manage_logs")
async def manage_logs(callback: types.CallbackQuery):
    logs = await rq.get_today_logs(callback.from_user.id)
    if not logs:
        return await callback.answer("Записів немає!", show_alert=True)

    await callback.message.edit_text("Оберіть запис для видалення:",
                                     reply_markup=get_edit_logs_keyboard(logs))


@diary_router.callback_query(F.data.startswith("delete_log_"))
async def delete_log_handler(callback: types.CallbackQuery):
    log_id = int(callback.data.split("_")[2])
    await rq.delete_log(log_id, callback.from_user.id)

    logs = await rq.get_today_logs(callback.from_user.id)
    if not logs:
        await callback.message.edit_text("Всі записи видалено.", reply_markup=None)
    else:
        await callback.message.edit_text("Запис видалено. Щось ще?",
                                         reply_markup=get_edit_logs_keyboard(logs))
    await callback.answer("Видалено")