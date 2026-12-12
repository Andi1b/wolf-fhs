"""Validated FHS holding-register number entities."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .fhs_registers import WRITABLE_REGISTERS


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data["coordinator"]
    async_add_entities(
        WolfFHSNumber(coordinator, address, definition)
        for address, definition in WRITABLE_REGISTERS.items()
    )


class WolfFHSNumber(CoordinatorEntity, NumberEntity):
    def __init__(self, coordinator, address, definition):
        super().__init__(coordinator)
        _key, name, minimum, maximum, unit, _writable = definition
        self.address = address
        self._minimum = minimum
        self._maximum = maximum
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.slave}_holding_write_{address}"
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_step = 1
        self._attr_native_unit_of_measurement = unit
        self._attr_mode = NumberMode.BOX
        self._attr_has_entity_name = True
        self._attr_extra_state_attributes = {
            "modbus_function": "FC06",
            "modbus_address": address,
        }

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        return self.coordinator.data["holding"].get(self.address)

    async def async_set_native_value(self, value):
        try:
            await self.coordinator.async_write(self.address, int(value))
        except Exception as err:
            raise HomeAssistantError(
                f"FHS-Schreibzugriff fehlgeschlagen. Prüfe insbesondere Only RD: {err}"
            ) from err
