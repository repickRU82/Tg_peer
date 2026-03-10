from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def admin_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👤 Пользователи"), KeyboardButton(text="📊 Подписки")],
            [KeyboardButton(text="💳 Платежи"), KeyboardButton(text="🌐 VPN peers")],
            [KeyboardButton(text="📢 Рассылка"), KeyboardButton(text="⚙️ Настройки")],
        ],
        resize_keyboard=True,
    )
