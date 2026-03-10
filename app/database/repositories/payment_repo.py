from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.payment import Payment, PaymentStatus


class PaymentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_waiting(self, user_id: int, subscription_id: int, amount: int) -> Payment:
        payment = Payment(user_id=user_id, subscription_id=subscription_id, amount=amount, status=PaymentStatus.WAITING)
        self.session.add(payment)
        await self.session.flush()
        return payment

    async def mark_confirmed(self, payment: Payment) -> Payment:
        payment.status = PaymentStatus.CONFIRMED
        payment.paid_at = datetime.utcnow()
        await self.session.flush()
        return payment

    async def get_waiting_by_id(self, payment_id: int) -> Payment | None:
        query = select(Payment).where(Payment.id == payment_id, Payment.status == PaymentStatus.WAITING)
        return (await self.session.execute(query)).scalar_one_or_none()
