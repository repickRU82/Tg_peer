from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.scheduler.jobs import check_expired_subscriptions, check_peer_status, cleanup_payments, send_expire_notifications


def setup_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_expired_subscriptions, "interval", minutes=5)
    scheduler.add_job(send_expire_notifications, "interval", hours=6)
    scheduler.add_job(cleanup_payments, "interval", hours=2)
    scheduler.add_job(check_peer_status, "interval", minutes=15)
    return scheduler
