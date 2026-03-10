from sqlalchemy import select

from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.tariff import Tariff
from app.database.models.user import User
from app.services.payment_service import PaymentService

router = Router()


@router.message(F.text.regexp(r"^\d+$"))
async def create_payment(message: Message, session: AsyncSession) -> None:
    tariff_id = int(message.text)
    user = await session.scalar(select(User).where(User.telegram_id == message.from_user.id))
    tariff = await session.get(Tariff, tariff_id)
    if not user or not tariff:
        return

    subscription, payment = await PaymentService(session).create_pending_purchase(user_id=user.id, tariff=tariff)
    await session.commit()
    await message.answer(
        "Заявка создана. Отправьте чек в ответ этим сообщением.\n"
        f"subscription_id={subscription.id}, payment_id={payment.id}, amount={payment.amount}"
    )
