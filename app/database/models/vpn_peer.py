from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class VpnPeer(Base):
    __tablename__ = "vpn_peers"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    subscription_id: Mapped[int] = mapped_column(ForeignKey("subscriptions.id", ondelete="CASCADE"), index=True)
    public_key: Mapped[str] = mapped_column(String(255))
    private_key_encrypted: Mapped[str] = mapped_column(String(1024))
    preshared_key_encrypted: Mapped[str] = mapped_column(String(1024))
    assigned_ip: Mapped[str] = mapped_column(String(32), unique=True)
    mikrotik_peer_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="vpn_peers")
    subscription = relationship("Subscription", back_populates="vpn_peer")
