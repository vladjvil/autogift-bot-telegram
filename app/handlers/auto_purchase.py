from typing import Optional

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.exceptions import TelegramBadRequest

from app.database.crud.auto_purchase import get_user_settings, update_settings, get_channel_settings, \
    update_channel_settings
from app.keyboards.auto_purchase import (
    get_auto_purchase_settings,
    get_price_buttons,
    get_supply_limit_buttons,
    get_cycles_buttons,
)

from app.keyboards.callback import AutoPurchaseSettingsCallback, AutoPurchaseSettingsForChannelsCallback
from app.loader import bot

router = Router()


@router.callback_query(AutoPurchaseSettingsCallback.filter())
async def show_auto_purchase_settings(callback: CallbackQuery, callback_data: AutoPurchaseSettingsCallback, state: FSMContext):
    """Показать настройки автопокупки"""
    data = await state.get_data()

    is_channel_mode = data.get("channel_mode", False)

    if is_channel_mode:
        channel_id = data.get("channel_id")
        channel_link = data.get("channel_username", "")

        if callback_data.type == "min_price":
            await update_channel_settings(channel_id, min_price=callback_data.number)
        elif callback_data.type == "max_price":
            await update_channel_settings(channel_id, max_price=callback_data.number)
        elif callback_data.type == "supply_limit":
            await update_channel_settings(channel_id, supply_limit=callback_data.number)
        elif callback_data.type == "cycles":
            await update_channel_settings(channel_id, purchase_cycles=callback_data.number)
        elif callback_data.type == "is_enabled":
            await update_channel_settings(channel_id, is_enabled=callback_data.number)

        settings = await get_channel_settings(channel_id)

        header = f"⚙️ Настройки автопокупки для канала @{channel_link}"
    else:
        if callback_data.type == "min_price":
            await update_settings(callback.from_user.id, min_price=callback_data.number)
        elif callback_data.type == "max_price":
            await update_settings(callback.from_user.id, max_price=callback_data.number)
        elif callback_data.type == "supply_limit":
            await update_settings(callback.from_user.id, supply_limit=callback_data.number)
        elif callback_data.type == "cycles":
            await update_settings(callback.from_user.id, purchase_cycles=callback_data.number)
        elif callback_data.type == "is_enabled":
            await update_settings(callback.from_user.id, is_enabled=callback_data.number)

        settings = await get_user_settings(callback.from_user.id)

        header = "⚙️ Настройки автопокупки"

    await callback.message.edit_text(
        f"{header}\n\n"
        f"Статус: {'🟢 Включено' if settings.is_enabled else '🔴 Выключено'}\n\n"
        "Лимит цены:\n"
        f"От {settings.min_price} до {settings.max_price} ⭐️\n\n"
        f"Лимит саплая: {settings.supply_limit}\n\n"
        f"Количество циклов: {settings.purchase_cycles}",
        reply_markup=get_auto_purchase_settings(is_auto_purchase=settings.is_enabled)
    )


@router.message(F.text.startswith("@"), StateFilter("awaiting_channel_username"))
async def receive_channel_username(message: Message, state: FSMContext):
    """Получение username канала"""
    username = message.text.strip()

    channel_id = await get_chat_id_by_username(username)
    if not channel_id:
        await message.answer("❌ Не удалось найти канал. Убедись, что бот добавлен как админ.")
        return

    # Сохраняем в состояние
    await state.update_data(
        channel_mode=True,
        channel_id=channel_id,
        channel_username=username
    )
    await state.clear()

    settings = await get_channel_settings(channel_id)

    await message.answer(
        f"⚙️ Настройки автопокупки для канала {username}\n\n"
        f"Статус: {'🟢 Включено' if settings.is_enabled else '🔴 Выключено'}\n\n"
        "Лимит цены:\n"
        f"От {settings.min_price} до {settings.max_price} ⭐️\n\n"
        f"Лимит саплая: {settings.supply_limit}\n\n"
        f"Количество циклов: {settings.purchase_cycles}",
        reply_markup=get_auto_purchase_settings(is_auto_purchase=settings.is_enabled)
    )


@router.callback_query(F.data == "back_to_user_settings")
async def back_to_user_settings(callback: CallbackQuery, state: FSMContext):
    """Вернуться к настройкам пользователя"""
    await state.clear()

    settings = await get_user_settings(callback.from_user.id)

    await callback.message.edit_text(
        "⚙️ Настройки автопокупки\n\n"
        f"Статус: {'🟢 Включено' if settings.is_enabled else '🔴 Выключено'}\n\n"
        "Лимит цены:\n"
        f"От {settings.min_price} до {settings.max_price} ⭐️\n\n"
        f"Лимит саплая: {settings.supply_limit}\n\n"
        f"Количество циклов: {settings.purchase_cycles}",
        reply_markup=get_auto_purchase_settings(is_auto_purchase=settings.is_enabled)
    )


async def get_chat_id_by_username(username: str) -> Optional[int]:
    try:
        chat = await bot.get_chat(username)
        return chat.id  # Это будет -100xxxxxxxxxx
    except TelegramBadRequest:
        return None


@router.callback_query(F.data == "channel")
async def ask_channel_username(callback: CallbackQuery, state: FSMContext):
    """Запрос username канала"""
    await callback.message.answer("📢 Пришли username канала в формате @channelusername")
    await state.set_state("awaiting_channel_username")

@router.callback_query(F.data == "min_price")
async def show_min_price_settings(callback: CallbackQuery):
    """Показать настройки минимальной цены"""
    await callback.message.edit_text(
        "Выбери новый минимум цены для автопокупки:\n(бот не отправит подарок дешевле установленного лимита)",
        reply_markup=get_price_buttons(type="min_price")
    )


@router.callback_query(F.data == "max_price")
async def show_max_price_settings(callback: CallbackQuery):
    """Показать настройки максимальной цены"""
    await callback.message.edit_text(
        "Выбери новый максимум цены для автопокупки:\n(бот не отправит подарок дороже установленного лимита)",
        reply_markup=get_price_buttons(type="max_price")
    )


@router.callback_query(F.data == "supply_limit")
async def show_supply_limit_settings(callback: CallbackQuery):
    """Показать настройки лимита саплая"""
    await callback.message.edit_text(
        "Выбери новый лимит саплая для автопокупки:\n(бот не отправит подарок, если их выпущено больше установленного лимита)",
        reply_markup=get_supply_limit_buttons()
    )


@router.callback_query(F.data == "cycles")
async def show_cycles_settings(callback: CallbackQuery):
    """Показать настройки количества циклов"""
    await callback.message.edit_text(
        "Выбери новое количество циклов автопокупки:\n(то, сколько раз бот купит новый подарок, например: выходит 3 подарка, циклов 2 - бот купит каждый по 2 раза = 6 подарков)",
        reply_markup=get_cycles_buttons()
    )