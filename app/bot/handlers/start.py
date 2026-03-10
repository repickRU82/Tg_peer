import structlog
from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards.admin_menu import admin_menu
from app.bot.keyboards.main_menu import main_menu
from app.config import get_settings
from app.database.repositories.tariff_repo import TariffRepository
from app.database.repositories.user_repo import UserRepository

logger = structlog.get_logger(__name__)
router = Router()


@router.message(CommandStart())
async def start_handler(message: Message, session: AsyncSession) -> None:
    settings = get_settings()
    user_repo = UserRepository(session)
    user = await user_repo.get_or_create(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
        language=message.from_user.language_code,
        is_admin=message.from_user.id in settings.admin_ids,
    )
    await TariffRepository(session).seed_defaults()
    await session.commit()
    logger.info("user_login", user_id=user.id, telegram_id=user.telegram_id)

    markup = admin_menu() if user.is_admin else main_menu()
    await message.answer("Добро пожаловать в VPN Service Bot.", reply_markup=markup)


@router.message(F.text == "🌐 Купить VPN")
async def buy_vpn(message: Message, session: AsyncSession) -> None:
    tariffs = await TariffRepository(session).list_active()
    if not tariffs:
        await message.answer("Тарифы временно недоступны")
        return
    lines = [f"{t.id}. {t.name} — {t.price} RUB" for t in tariffs]
    await message.answer("Выберите тариф ID и отправьте его числом:\n" + "\n".join(lines))
