"""Writable numeric WOLF FHS holding registers."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, WRITABLE_REGISTERS


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        WolfFHSNumber(coordinator, address, definition)
        for address, definition in WRITABLE_REGISTERS.items()
    )


class WolfFHSNumber(CoordinatorEntity, NumberEntity):
    """Number entity for a documented and explicitly writable FHS parameter."""

    def __init__(self, coordinator, address, definition):
        super().__init__(coordinator)
        _key, name, minimum, maximum, unit, _writable = definition
        self.address = address
        self._minimum = minimum
        self._maximum = maximum
        self._attr_name = name
        self._attr_unique_id = (
            f"{coordinator.host}_{coordinator.slave}_holding_write_{address}"
        )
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
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, f"{self.coordinator.host}_{self.coordinator.slave}")},
            "name": "WOLF Brauchwasser Wärmepumpe",
            "manufacturer": "WOLF",
            "model": "FHS-280",
        }

    @property
    def available(self):
        if not super().available:
            return False
        # Hide all write controls while the appliance reports Only RD.
        holding = (self.coordinator.data or {}).get("holding", {})
        if holding.get(117) != 1:
            return False
        if self.address in (15, 16, 30, 31, 32):
            fan_type = (self.coordinator.data or {}).get("holding", {}).get(29)
            if fan_type not in (0, 1):
                return False
            if self.address in (30, 31, 32) and fan_type != 1:
                return False
        return True

    @property
    def native_max_value(self):
        fan_type = (self.coordinator.data or {}).get("holding", {}).get(29)
        if self.address == 15:
            return 1 if fan_type == 0 else 3 if fan_type == 1 else 0
        if self.address == 16:
            return 2 if fan_type == 0 else 3 if fan_type == 1 else 0
        if self.address in (30, 31, 32):
            return 100 if fan_type == 1 else 0
        return self._maximum

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        return self.coordinator.data["holding"].get(self.address)

    async def async_set_native_value(self, value):
        try:
            await self.coordinator.async_write_register(self.address, int(value))
        except Exception as err:
            raise HomeAssistantError(str(err)) from err
