from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.subscription import Subscription, SubscriptionStatus


class SubscriptionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_pending(self, user_id: int, tariff_id: int) -> Subscription:
        subscription = Subscription(user_id=user_id, tariff_id=tariff_id, status=SubscriptionStatus.PENDING)
        self.session.add(subscription)
        await self.session.flush()
        return subscription

    async def activate(self, subscription: Subscription, duration_days: int) -> Subscription:
        now = datetime.utcnow()
        subscription.status = SubscriptionStatus.ACTIVE
        if subscription.expire_at and subscription.expire_at > now:
            subscription.expire_at = subscription.expire_at + timedelta(days=duration_days)
        else:
            subscription.start_at = now
            subscription.expire_at = now + timedelta(days=duration_days)
        await self.session.flush()
        return subscription

    async def find_expired_active(self, now: datetime) -> list[Subscription]:
        query = select(Subscription).where(
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.expire_at.is_not(None),
            Subscription.expire_at < now,
        )
        return list((await self.session.execute(query)).scalars().all())
