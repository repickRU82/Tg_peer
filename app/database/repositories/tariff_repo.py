from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.tariff import Tariff


class TariffRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_active(self) -> list[Tariff]:
        query = select(Tariff).where(Tariff.is_active.is_(True)).order_by(Tariff.duration_days)
        return list((await self.session.execute(query)).scalars().all())

    async def seed_defaults(self) -> None:
        existing = await self.list_active()
        if existing:
            return
        self.session.add_all(
            [
                Tariff(name="1 месяц", duration_days=30, price=300, max_devices=1),
                Tariff(name="3 месяца", duration_days=90, price=800, max_devices=2),
                Tariff(name="6 месяцев", duration_days=180, price=1500, max_devices=3),
                Tariff(name="12 месяцев", duration_days=365, price=2800, max_devices=5),
            ]
        )
        await self.session.flush()
