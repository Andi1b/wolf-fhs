"""Home Assistant coordinator for the upstream WOLF CWL controller."""
from __future__ import annotations
import logging
from datetime import timedelta
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from wolf_325 import CommunicationError
_LOGGER = logging.getLogger(__name__)

class WolfCWLCoordinator(DataUpdateCoordinator):
    """Poll the CWL controller and publish its cached snapshot."""
    def __init__(self, hass, entry, controller):
        self.config_entry = entry
        self.controller = controller
        self.slave = entry.data["slave"]
        self.device_type = "cwl"
        interval = int(entry.options.get("scan_interval", entry.data.get("scan_interval", 30)))
        super().__init__(hass, _LOGGER, name=f"WOLF CWL-2-400 ({self.slave})", update_interval=timedelta(seconds=interval))
    async def _async_update_data(self):
        try:
            await self.controller.poll_once()
            return self.controller.snapshot()
        except CommunicationError as err:
            raise UpdateFailed(f"CWL nicht erreichbar: {err}") from err
