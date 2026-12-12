"""Boolean setting controls for WOLF CWL appliances."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from .cwl_entities import WolfCwlEntity, entity_specs
async def async_setup_entry(hass, entry, async_add_entities):
    if entry.runtime_data["device_type"] != "cwl":
        return
    async_add_entities(WolfCwlSwitch(entry, spec) for spec in entity_specs() if spec["platform"] == "switch")
class WolfCwlSwitch(WolfCwlEntity, SwitchEntity):
    @property
    def is_on(self):
        value = self.coordinator.controller.get_value(self.spec["key"])
        return value if isinstance(value, bool) else None
    async def async_turn_on(self, **kwargs):
        await self._set(True)
    async def async_turn_off(self, **kwargs):
        await self._set(False)
    async def _set(self, value):
        try:
            await self.coordinator.controller.set_setting(self.spec["key"], value)
            await self.coordinator.async_request_refresh()
        except Exception as err:
            raise HomeAssistantError(f"CWL-Schaltvorgang fehlgeschlagen: {err}") from err
