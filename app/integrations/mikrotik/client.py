import uuid

from pydantic import BaseModel


class MikroTikSettings(BaseModel):
    host: str
    port: int
    user: str
    password: str
    use_ssl: bool = False


class MikroTikClient:
    def __init__(self, settings: MikroTikSettings):
        self.settings = settings

    @classmethod
    def from_settings(cls, app_settings) -> "MikroTikClient":
        return cls(
            MikroTikSettings(
                host=app_settings.mikrotik_host,
                port=app_settings.mikrotik_port,
                user=app_settings.mikrotik_user,
                password=app_settings.mikrotik_password,
                use_ssl=app_settings.mikrotik_use_ssl,
            )
        )

    async def add_peer(self, public_key: str, preshared_key: str, allowed_ip: str) -> str:
        _ = (public_key, preshared_key, allowed_ip)
        return str(uuid.uuid4())

    async def disable_peer(self, mikrotik_peer_id: str) -> None:
        _ = mikrotik_peer_id

    async def remove_peer(self, mikrotik_peer_id: str) -> None:
        _ = mikrotik_peer_id
