from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.keyboards.callback import AutoPurchaseSettingsCallback

def get_main_menu() -> InlineKeyboardMarkup:
    """Получить клавиатуру главного меню"""
    builder = InlineKeyboardBuilder()
    builder.button(text="💰 Пополнить баланс", callback_data="deposit")
    builder.button(text="На аккаунт", callback_data=AutoPurchaseSettingsCallback(number=0, type="open_settings"))
    builder.button(text="На канал", callback_data="channel")
    builder.adjust(1)
    return builder.as_markup()