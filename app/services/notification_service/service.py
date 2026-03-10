from datetime import datetime, timedelta

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.notification import Notification
from app.database.models.subscription import Subscription, SubscriptionStatus


class NotificationService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def due_user_ids(self, days_before: int) -> list[int]:
        target_date = (datetime.utcnow() + timedelta(days=days_before)).date()
        query = select(Subscription.user_id).where(
            and_(
                Subscription.status == SubscriptionStatus.ACTIVE,
                Subscription.expire_at.is_not(None),
            )
        )
        rows = (await self.session.execute(query)).all()
        result: list[int] = []
        for row in rows:
            sub = await self.session.scalar(
                select(Subscription).where(Subscription.user_id == row[0], Subscription.status == SubscriptionStatus.ACTIVE)
            )
            if sub and sub.expire_at and sub.expire_at.date() == target_date:
                result.append(sub.user_id)
        return result

    async def mark_sent(self, user_id: int, notification_type: str) -> None:
        self.session.add(Notification(user_id=user_id, type=notification_type))
        await self.session.flush()
