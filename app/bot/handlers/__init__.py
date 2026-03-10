from aiogram import Dispatcher

from app.bot.handlers import admin, payment, start


def register_handlers(dp: Dispatcher) -> None:
    dp.include_router(start.router)
    dp.include_router(payment.router)
    dp.include_router(admin.router)
