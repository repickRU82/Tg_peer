from datetime import datetime

import structlog

from app.config import get_settings
from app.database.session import SessionLocal
from app.services.notification_service import NotificationService
from app.services.payment_service import PaymentService
from app.services.subscription_service import SubscriptionService

logger = structlog.get_logger(__name__)


async def check_expired_subscriptions() -> None:
    async with SessionLocal() as session:
        count = await SubscriptionService(session).expire_due(get_settings())
        await session.commit()
        logger.info("check_expired_subscriptions", count=count)


async def send_expire_notifications() -> None:
    async with SessionLocal() as session:
        service = NotificationService(session)
        for days in (3, 1, 0):
            users = await service.due_user_ids(days)
            for user_id in users:
                await service.mark_sent(user_id, f"expire_in_{days}d")
        await session.commit()
        logger.info("send_expire_notifications_done", at=datetime.utcnow().isoformat())


async def cleanup_payments() -> None:
    async with SessionLocal() as session:
        count = await PaymentService(session).cleanup_waiting()
        await session.commit()
        logger.info("cleanup_payments", waiting_count=count)


async def check_peer_status() -> None:
    logger.info("check_peer_status", status="placeholder")
