import asyncio

from aiogram import Bot, Dispatcher

from app.bot.handlers import register_handlers
from app.bot.middlewares.db import DbSessionMiddleware
from app.config import get_settings
from app.database.base import Base
from app.database.session import engine
from app.logging import setup_logging
from app.scheduler.runner import setup_scheduler


async def prepare_database() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def main() -> None:
    settings = get_settings()
    setup_logging()
    await prepare_database()

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.message.middleware(DbSessionMiddleware())
    register_handlers(dp)

    scheduler = setup_scheduler()
    scheduler.start()

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
