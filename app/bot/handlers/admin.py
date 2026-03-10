from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.services.payment_service import PaymentService

router = Router()


@router.message(F.text.regexp(r"^/confirm_payment\s+\d+$"))
async def confirm_payment(message: Message, session: AsyncSession) -> None:
    settings = get_settings()
    if message.from_user.id not in settings.admin_ids:
        await message.answer("Недостаточно прав")
        return

    payment_id = int(message.text.split()[1])
    payment, config = await PaymentService(session).confirm_manual_payment(payment_id)
    await session.commit()
    await message.answer(f"Оплата {payment.id} подтверждена. Конфиг:\n\n{config}")
