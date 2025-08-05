from aiogram.filters.callback_data import CallbackData


class AutoPurchaseSettingsCallback(CallbackData, prefix="account"):
    type: str
    number: int


class AutoPurchaseSettingsForChannelsCallback(CallbackData, prefix="channel"):
    type: str
    number: int