"""Enum setting controls for WOLF CWL appliances."""
from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import HomeAssistantError
from .cwl_entities import WolfCwlEntity, entity_specs
async def async_setup_entry(hass, entry, async_add_entities):
    if entry.runtime_data["device_type"] != "cwl":
        return
    async_add_entities(WolfCwlSelect(entry, spec) for spec in entity_specs() if spec["platform"] == "select")
class WolfCwlSelect(WolfCwlEntity, SelectEntity):
    def __init__(self, entry, spec):
        super().__init__(entry, spec)
        self._attr_options = list(spec["register"].enum.values())
    @property
    def current_option(self):
        value = self.coordinator.controller.get_value(self.spec["key"])
        return value if isinstance(value, str) else None
    async def async_select_option(self, option):
        try:
            await self.coordinator.controller.set_setting(self.spec["key"], option)
            await self.coordinator.async_request_refresh()
        except Exception as err:
            raise HomeAssistantError(f"CWL-Auswahl fehlgeschlagen: {err}") from err
