"""Numeric setting controls for both WOLF devices."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .fhs_registers import WRITABLE_REGISTERS

async def async_setup_entry(hass, entry, async_add_entities):
    runtime = entry.runtime_data
    if runtime["device_type"] == "fhs":
        coordinator = runtime["coordinator"]
        async_add_entities(WolfFHSNumber(coordinator, address, definition) for address, definition in WRITABLE_REGISTERS.items())
        return
    from wolf_325 import REGISTERS
    from .cwl_entities import WolfCwlEntity, entity_specs
    async_add_entities(WolfCwlNumber(entry, spec) for spec in entity_specs() if spec["platform"] == "number")

class WolfFHSNumber(CoordinatorEntity, NumberEntity):
    def __init__(self, coordinator, address, definition):
        super().__init__(coordinator)
        _key, name, minimum, maximum, unit, _writable = definition
        self.address, self._minimum, self._maximum = address, minimum, maximum
        self._attr_name, self._attr_unique_id = name, f"{coordinator.slave}_holding_write_{address}"
        self._attr_native_min_value, self._attr_native_max_value = minimum, maximum
        self._attr_native_step, self._attr_native_unit_of_measurement = 1, unit
        self._attr_mode, self._attr_has_entity_name = NumberMode.BOX, True
        self._attr_extra_state_attributes = {"modbus_function": "FC06", "modbus_address": address}
    @property
    def native_value(self):
        return self.coordinator.data["holding"].get(self.address) if self.coordinator.data else None
    async def async_set_native_value(self, value):
        try:
            await self.coordinator.async_write(self.address, int(value))
        except Exception as err:
            raise HomeAssistantError(f"FHS-Schreibzugriff fehlgeschlagen. Prüfe insbesondere Only RD: {err}") from err

class WolfCwlNumber(WolfCwlEntity, NumberEntity):
    _attr_mode = NumberMode.BOX
    def __init__(self, entry, spec):
        super().__init__(entry, spec)
        register = spec["register"]
        self._attr_native_min_value = min((register.minimum, *register.extra_values)) if register.minimum is not None else 0
        self._attr_native_max_value = register.maximum
        self._attr_native_step = register.step or 1
        self._attr_native_unit_of_measurement = spec["unit"]
    @property
    def native_value(self):
        value = self.coordinator.controller.get_value(self.spec["key"])
        return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None
    async def async_set_native_value(self, value):
        try:
            await self.coordinator.controller.set_setting(self.spec["key"], value)
            await self.coordinator.async_request_refresh()
        except Exception as err:
            raise HomeAssistantError(f"CWL-Einstellung fehlgeschlagen: {err}") from err
