from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from utils.states import Workout
from utils.workout_data import WORKOUT_PLAN
from keyboards.reply import main_menu, cancel_kb
import database.requests as rq

workout_router = Router()


@workout_router.message(F.text == "Скасувати ❌")
async def cmd_cancel_workout(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Тренування скасовано.", reply_markup=main_menu)


@workout_router.message(F.text == "Тренування")
async def start_workout(message: types.Message, state: FSMContext):
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🟢 Легкий", callback_data="set_diff_Легкий")],
        [types.InlineKeyboardButton(text="🟡 Середній", callback_data="set_diff_Середній")],
        [types.InlineKeyboardButton(text="🔴 Важкий", callback_data="set_diff_Важкий")]
    ])

    await message.answer("Оберіть рівень складності тренування:", reply_markup=cancel_kb)
    await message.answer("Рівні складності:", reply_markup=kb)
    await state.set_state(Workout.waiting_for_difficulty)


@workout_router.callback_query(F.data.startswith("set_diff_"))
async def show_workout_plan(callback: types.CallbackQuery, state: FSMContext):
    difficulty = callback.data.split("_")[2]
    plan = WORKOUT_PLAN[difficulty]

    await state.update_data(difficulty=difficulty, burned=plan['calories'])

    text = (f"🏋️ *Ваш план ({difficulty}):*\n\n"
            f"{plan['exercises']}\n\n"
            f"🔥 Спалиш приблизно: *{plan['calories']} ккал*")

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="✅ Завершити", callback_data="finish_workout")],
        [types.InlineKeyboardButton(text="❌ Скасувати", callback_data="cancel_workout_call")]
    ])

    await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")


@workout_router.callback_query(F.data == "finish_workout")
async def finish_workout(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()

    # Зберігаємо в базу
    await rq.add_workout_log(callback.from_user.id, "Загальне", data['difficulty'], data['burned'])

    await state.clear()
    await callback.message.delete()
    await callback.message.answer(f"🎉 Чудова робота! Ви спалили *{data['burned']} ккал*.",
                                  reply_markup=main_menu, parse_mode="Markdown")


@workout_router.callback_query(F.data == "cancel_workout_call")
async def cancel_workout_inline(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.delete()
    await callback.message.answer("Тренування скасовано.", reply_markup=main_menu)