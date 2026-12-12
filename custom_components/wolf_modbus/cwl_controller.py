"""WOLF CWL controller adapter using the integration-wide gateway socket."""
from __future__ import annotations
from wolf_325 import DEFAULT_CONFIG, MemoryProfileRepository, WolfCWL2

class SharedTransportWolfCWL2(WolfCWL2):
    """Preserve upstream controller logic while sharing the physical transport."""
    @classmethod
    def create(cls, gateway, host: str, port: int, slave: int):
        import copy
        config = copy.deepcopy(DEFAULT_CONFIG)
        config["connection"].update({"host": host, "port": port, "device_id": slave, "transport": "modbus_tcp"})
        config["persistence"].update({"restore_on_startup": False, "restore_on_reconnect": False, "enforce_desired_state": False})
        config["profiles_dir"] = None
        config["state_file"] = None
        controller = cls.from_config(config, profile_repository=MemoryProfileRepository())
        controller._shared_gateway = gateway
        controller._client = gateway.client
        controller._io_lock = gateway.lock
        controller._suppress_gateway_close = False
        return controller
    async def _connect_locked(self):
        await self._shared_gateway.connect_locked()
        self._client = self._shared_gateway.client
    def _close_client_locked(self):
        # A failed Modbus transaction invalidates the shared socket for both devices.
        # Normal unload is suppressed by stop() so another lease is not interrupted.
        if not self._suppress_gateway_close:
            self._shared_gateway.client.close()
        self._client = self._shared_gateway.client
    async def stop(self):
        self._suppress_gateway_close = True
        try:
            await super().stop()
        finally:
            self._suppress_gateway_close = False
