"""Adapter that runs the CWL controller over the shared WOLF gateway socket."""

from __future__ import annotations

from typing import Any

from wolf_325 import MemoryProfileRepository, WolfCWL2

from .gateway import GatewayConnection


class SharedTransportWolfCWL2(WolfCWL2):
    """Keep the upstream CWL logic while delegating transport ownership."""

    def __init__(self, gateway: GatewayConnection, config: dict[str, Any]) -> None:
        super().__init__()
        self._shared_gateway = gateway
        self._client = gateway.client
        # The upstream controller's request lock is the same lock used by FHS.
        self._io_lock = gateway.lock
        self.config = None
        self._runtime_config = config

    @classmethod
    async def create(
        cls, gateway: GatewayConnection, host: str, port: int, slave: int
    ) -> "SharedTransportWolfCWL2":
        """Build a host-owned controller configuration without local files."""
        from wolf_325 import DEFAULT_CONFIG

        import copy

        config = copy.deepcopy(DEFAULT_CONFIG)
        config["connection"].update(
            {
                "host": host,
                "port": port,
                "device_id": slave,
                "transport": "modbus_tcp",
            }
        )
        config["profiles_dir"] = None
        config["state_file"] = None
        controller = cls(gateway, config)
        controller.config = await controller.config_store.load()
        controller.profile_loader = MemoryProfileRepository()
        return controller

    async def _connect_locked(self) -> None:
        """Ensure the shared socket is connected; never create a private client."""
        await self._shared_gateway.connect_locked()
        self._client = self._shared_gateway.client

    def _close_client_locked(self) -> None:
        """Do not close the gateway socket from an individual CWL controller."""
        self._client = self._shared_gateway.client
