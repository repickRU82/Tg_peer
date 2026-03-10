import base64
import ipaddress
import secrets
from dataclasses import dataclass

from cryptography.fernet import Fernet
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database.models.vpn_peer import VpnPeer
from app.integrations.mikrotik.client import MikroTikClient


@dataclass
class PeerSecrets:
    private_key: str
    public_key: str
    preshared_key: str


class VpnService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.settings = get_settings()
        key = base64.urlsafe_b64encode(self.settings.key_encryption_secret.encode("utf-8")[:32].ljust(32, b"0"))
        self.cipher = Fernet(key)

    def _gen_key(self) -> str:
        return base64.b64encode(secrets.token_bytes(32)).decode("utf-8")

    def generate_keys(self) -> PeerSecrets:
        private_key = self._gen_key()
        return PeerSecrets(private_key=private_key, public_key=self._gen_key(), preshared_key=self._gen_key())

    async def allocate_ip(self) -> str:
        network = ipaddress.ip_network(self.settings.wg_network)
        used_query = select(VpnPeer.assigned_ip)
        used_ips = {row[0] for row in (await self.session.execute(used_query)).all()}
        for host in network.hosts():
            host_str = str(host)
            if host_str.endswith(".1"):
                continue
            if host_str not in used_ips:
                return host_str
        raise RuntimeError("No free IP addresses in pool")

    def encrypt(self, value: str) -> str:
        return self.cipher.encrypt(value.encode("utf-8")).decode("utf-8")

    def decrypt(self, value: str) -> str:
        return self.cipher.decrypt(value.encode("utf-8")).decode("utf-8")

    async def create_peer(self, user_id: int, subscription_id: int) -> tuple[VpnPeer, str]:
        keys = self.generate_keys()
        assigned_ip = await self.allocate_ip()
        mikrotik = MikroTikClient.from_settings(self.settings)
        mikrotik_id = await mikrotik.add_peer(public_key=keys.public_key, preshared_key=keys.preshared_key, allowed_ip=f"{assigned_ip}/32")

        peer = VpnPeer(
            user_id=user_id,
            subscription_id=subscription_id,
            public_key=keys.public_key,
            private_key_encrypted=self.encrypt(keys.private_key),
            preshared_key_encrypted=self.encrypt(keys.preshared_key),
            assigned_ip=assigned_ip,
            mikrotik_peer_id=mikrotik_id,
            is_enabled=True,
        )
        self.session.add(peer)
        await self.session.flush()

        config = self.build_config(keys.private_key, keys.preshared_key, assigned_ip)
        return peer, config

    def build_config(self, private_key: str, preshared_key: str, assigned_ip: str) -> str:
        return (
            "[Interface]\n"
            f"PrivateKey = {private_key}\n"
            f"Address = {assigned_ip}/32\n"
            f"DNS = {self.settings.wg_dns}\n\n"
            "[Peer]\n"
            f"PublicKey = {self.settings.wg_server_public_key}\n"
            f"PresharedKey = {preshared_key}\n"
            f"Endpoint = {self.settings.wg_endpoint}\n"
            f"AllowedIPs = {self.settings.wg_allowed_ips}\n"
            "PersistentKeepalive = 25\n"
        )
