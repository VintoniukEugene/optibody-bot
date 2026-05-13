from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from utils.states import SettingsState
import database.requests as rq
from keyboards.reply import main_menu

settings_router = Router()


# Головне меню налаштувань
@settings_router.message(F.text == "Налаштування")
async def show_settings(message: types.Message):
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="👤 Змінити ім'я", callback_data="change_name")],
        [types.InlineKeyboardButton(text="ℹ️ Про проєкт", callback_data="about_project")],
        [types.InlineKeyboardButton(text="⚠️ Видалити всі дані", callback_data="confirm_delete")]
    ])
    await message.answer("⚙️ *Налаштування профілю*\nОберіть потрібний пункт:",
                         reply_markup=kb, parse_mode="Markdown")


#Зміна імені
@settings_router.callback_query(F.data == "change_name")
async def change_name_init(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Напишіть ваше нове ім'я:")
    await state.set_state(SettingsState.waiting_for_name)


@settings_router.message(SettingsState.waiting_for_name)
async def process_new_name(message: types.Message, state: FSMContext):
    if len(message.text) > 20:
        return await message.answer("Ім'я занадто довге (макс. 20 символів).")

    await rq.update_user_name(message.from_user.id, message.text)
    await state.clear()
    await message.answer(f"Приємно познайомитись, *{message.text}*! Ім'я оновлено.",
                         reply_markup=main_menu, parse_mode="Markdown")


#Про проєкт
@settings_router.callback_query(F.data == "about_project")
async def about_info(callback: types.CallbackQuery):
    await callback.answer()
    about_text = (
        "🤖 *OptiBody Bot* v1.0\n\n"
        "Цей бот створений для підтримки здорового способу життя, "
        "контролю калорій та планування тренувань.\n\n"
        "🎓 *Розробник:* Вінтонюк Євген\n"
        "📍 *НУБіП України*\n"
        "Дипломний проєкт з розробки інтелектуальних систем."
    )
    await callback.message.answer(about_text, parse_mode="Markdown")


#Видалення даних
@settings_router.callback_query(F.data == "confirm_delete")
async def confirm_delete(callback: types.CallbackQuery):
    await callback.answer()
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="❌ ТАК, видалити все", callback_data="delete_all_final")],
        [types.InlineKeyboardButton(text="🔙 Скасувати", callback_data="cancel_settings")]
    ])
    await callback.message.edit_text(
        "❗ *ВИ ВПЕВНЕНІ?*\n\nВсі ваші дані (профіль, історія харчування та тренувань) будуть видалені безповоротно.",
        reply_markup=kb, parse_mode="Markdown")


@settings_router.callback_query(F.data == "delete_all_final")
async def delete_all(callback: types.CallbackQuery):
    await rq.delete_user_complete(callback.from_user.id)
    await callback.answer("Дані видалено", show_alert=True)
    await callback.message.edit_text("🗑 Всі ваші дані видалено. Натисніть /start, щоб почати знову.")


@settings_router.callback_query(F.data == "cancel_settings")
async def cancel_settings(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.delete()
    await callback.message.answer("Дію скасовано.", reply_markup=main_menu)