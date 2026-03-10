from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.payment import Payment, PaymentStatus
from app.database.models.subscription import Subscription
from app.database.models.tariff import Tariff
from app.database.repositories.payment_repo import PaymentRepository
from app.database.repositories.subscription_repo import SubscriptionRepository
from app.services.subscription_service import SubscriptionService
from app.services.vpn_service import VpnService


class PaymentService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.payment_repo = PaymentRepository(session)
        self.subscription_repo = SubscriptionRepository(session)

    async def create_pending_purchase(self, user_id: int, tariff: Tariff) -> tuple[Subscription, Payment]:
        subscription = await self.subscription_repo.create_pending(user_id=user_id, tariff_id=tariff.id)
        payment = await self.payment_repo.create_waiting(user_id=user_id, subscription_id=subscription.id, amount=tariff.price)
        return subscription, payment

    async def confirm_manual_payment(self, payment_id: int) -> tuple[Payment, str]:
        payment = await self.payment_repo.get_waiting_by_id(payment_id)
        if not payment:
            raise ValueError("Payment already processed or not found")

        payment = await self.payment_repo.mark_confirmed(payment)
        subscription = await self.session.get(Subscription, payment.subscription_id)
        tariff = await self.session.get(Tariff, subscription.tariff_id)
        await SubscriptionService(self.session).activate(subscription, tariff.duration_days)

        peer, config = await VpnService(self.session).create_peer(user_id=payment.user_id, subscription_id=subscription.id)
        _ = peer
        return payment, config

    async def cleanup_waiting(self, max_age_hours: int = 48) -> int:
        query = select(Payment).where(Payment.status == PaymentStatus.WAITING)
        waiting = list((await self.session.execute(query)).scalars().all())
        # Placeholder for age-based cleanup logic if needed in production
        return len(waiting)
