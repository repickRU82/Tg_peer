from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🌐 Купить VPN"), KeyboardButton(text="📊 Моя подписка")],
            [KeyboardButton(text="📱 Мои устройства"), KeyboardButton(text="💳 Оплата")],
            [KeyboardButton(text="ℹ️ Инструкция"), KeyboardButton(text="🆘 Поддержка")],
        ],
        resize_keyboard=True,
    )
