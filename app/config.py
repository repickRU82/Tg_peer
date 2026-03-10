from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    bot_token: str = Field(alias="BOT_TOKEN")
    database_url: str = Field(alias="DATABASE_URL")
    redis_url: str = Field(alias="REDIS_URL")
    admins: str = Field(default="", alias="ADMINS")

    wg_endpoint: str = Field(alias="WG_ENDPOINT")
    wg_server_public_key: str = Field(alias="WG_SERVER_PUBLIC_KEY")
    wg_dns: str = Field(default="1.1.1.1", alias="WG_DNS")
    wg_allowed_ips: str = Field(default="0.0.0.0/0", alias="WG_ALLOWED_IPS")
    wg_interface: str = Field(default="wg-vpn", alias="WG_INTERFACE")
    wg_network: str = Field(default="10.66.66.0/24", alias="WG_NETWORK")

    mikrotik_host: str = Field(alias="MIKROTIK_HOST")
    mikrotik_port: int = Field(default=8728, alias="MIKROTIK_PORT")
    mikrotik_user: str = Field(alias="MIKROTIK_USER")
    mikrotik_password: str = Field(alias="MIKROTIK_PASSWORD")
    mikrotik_use_ssl: bool = Field(default=False, alias="MIKROTIK_USE_SSL")

    key_encryption_secret: str = Field(alias="KEY_ENCRYPTION_SECRET")

    @property
    def admin_ids(self) -> set[int]:
        if not self.admins.strip():
            return set()
        return {int(x.strip()) for x in self.admins.split(",") if x.strip()}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
