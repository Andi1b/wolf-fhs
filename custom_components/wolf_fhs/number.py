"""Writable documented WOLF holding registers."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.exceptions import HomeAssistantError

from .const import CONF_ALLOW_WRITES, DOMAIN, WRITABLE_REGISTERS


async def async_setup_entry(hass, entry, async_add_entities):
    if not entry.options.get(CONF_ALLOW_WRITES, False):
        return
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        WolfFHSNumber(coordinator, address, definition)
        for address, definition in WRITABLE_REGISTERS.items()
    )


class WolfFHSNumber(CoordinatorEntity, NumberEntity):
    def __init__(self, coordinator, address, definition):
        super().__init__(coordinator)
        key, name, minimum, maximum, unit, _writable = definition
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
        return self.coordinator.data["holding"].get(self.address)

    async def async_set_native_value(self, value):
        if not self.coordinator.config_entry.options.get(CONF_ALLOW_WRITES, False):
            raise HomeAssistantError("Modbus-Schreibzugriff ist nicht freigegeben.")
        value = int(value)
        if value < self._minimum or value > self._maximum:
            raise HomeAssistantError("Wert außerhalb des dokumentierten WOLF-Bereichs.")
        if self.address in {26, 29, 114, 115, 116, 117}:
            raise HomeAssistantError("Dieses Register ist dauerhaft für Schreibzugriffe gesperrt.")
        result = await self.coordinator.client.write_register(
            address=self.address, value=value, device_id=self.coordinator.slave
        )
        if result.isError():
            raise HomeAssistantError(f"Modbus-Schreibfehler: {result}")
        await self.coordinator.async_request_refresh()
