"""Explicit one-shot actions for WOLF CWL appliances."""
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from .cwl_entities import WolfCwlEntity
async def async_setup_entry(hass, entry, async_add_entities):
    if entry.runtime_data["device_type"] != "cwl":
        return
    async_add_entities([WolfCwlButton(entry, "filter_reset_status", "Filterwarnung zurücksetzen")])
class WolfCwlButton(WolfCwlEntity, ButtonEntity):
    def __init__(self, entry, key, name):
        super().__init__(entry, {"key": key, "name": name, "register": None})
    async def async_press(self):
        try:
            await self.coordinator.controller.reset_filter_warning()
            await self.coordinator.async_request_refresh()
        except Exception as err:
            raise HomeAssistantError(f"Filterreset fehlgeschlagen: {err}") from err
