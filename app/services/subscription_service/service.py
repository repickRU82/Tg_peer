from datetime import datetime, timedelta

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.payment import Payment
from app.database.models.subscription import SubscriptionStatus
from app.database.repositories.subscription_repo import SubscriptionRepository
from app.integrations.mikrotik.client import MikroTikClient

logger = structlog.get_logger(__name__)


class SubscriptionService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = SubscriptionRepository(session)

    async def activate(self, subscription, duration_days: int):
        now = datetime.utcnow()
        subscription.status = SubscriptionStatus.ACTIVE
        if subscription.expire_at and subscription.expire_at > now:
            subscription.expire_at = subscription.expire_at + timedelta(days=duration_days)
        else:
            subscription.start_at = now
            subscription.expire_at = now + timedelta(days=duration_days)
        await self.session.flush()
        logger.info("subscription_activated", subscription_id=subscription.id, expire_at=subscription.expire_at)
        return subscription

    async def expire_due(self, app_settings) -> int:
        expired = await self.repo.find_expired_active(datetime.utcnow())
        mikrotik = MikroTikClient.from_settings(app_settings)
        for sub in expired:
            if sub.vpn_peer and sub.vpn_peer.mikrotik_peer_id:
                await mikrotik.disable_peer(sub.vpn_peer.mikrotik_peer_id)
                sub.vpn_peer.is_enabled = False
            sub.status = SubscriptionStatus.EXPIRED
            logger.info("subscription_expired", subscription_id=sub.id, user_id=sub.user_id)
        await self.session.flush()
        return len(expired)
