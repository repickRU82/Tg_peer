from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create(
        self, telegram_id: int, username: str | None, full_name: str | None, language: str | None, is_admin: bool
    ) -> User:
        query = select(User).where(User.telegram_id == telegram_id)
        user = (await self.session.execute(query)).scalar_one_or_none()
        if user:
            return user
        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            language=language,
            is_admin=is_admin,
        )
        self.session.add(user)
        await self.session.flush()
        return user
