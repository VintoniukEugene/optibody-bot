from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup


def get_edit_logs_keyboard(logs):
    builder = InlineKeyboardBuilder()

    for log in logs:
        builder.button(text=f"❌ {log.product_name} ({log.calories} ккал)",
                       callback_data=f"delete_log_{log.id}")

    builder.button(text="🔙 Назад", callback_data="back_to_diary")

    builder.adjust(1)
    return builder.as_markup()