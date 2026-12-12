"""Sensors for WOLF FHS input and holding registers."""
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfElectricPotential, UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, HOLDING_REGISTERS, INPUT_REGISTERS


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for address, (key, name) in INPUT_REGISTERS.items():
        unit = "d" if address == 17 else None
        entities.append(
            WolfFHSRegisterSensor(coordinator, "input", address, key, name, unit)
        )
    for address, (key, name, _minimum, _maximum, unit, _writable) in HOLDING_REGISTERS.items():
        entities.append(
            WolfFHSRegisterSensor(coordinator, "holding", address, key, name, unit)
        )
    async_add_entities(entities)


class WolfFHSRegisterSensor(CoordinatorEntity, SensorEntity):
    """Expose one FHS register as a sensor."""

    def __init__(self, coordinator, table, address, key, name, unit=None):
        super().__init__(coordinator)
        self.table = table
        self.address = address
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.host}_{coordinator.slave}_{table}_{address}"
        self._attr_has_entity_name = True
        self._attr_native_unit_of_measurement = unit
        if key in ("T1", "T2", "T3") or unit == "°C":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif table == "input" and address == 15:
            self._attr_native_unit_of_measurement = UnitOfElectricPotential.VOLT
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif unit in ("%", "Tage", "d"):
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_extra_state_attributes = {
            "modbus_function": "FC04" if table == "input" else "FC03",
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
        # The DA0 0-10 V output is specified only for an EC fan.
        if self.table == "input" and self.address == 15:
            fan_type = (self.coordinator.data or {}).get("holding", {}).get(29)
            return fan_type == 1
        return True

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        if self.table == "input":
            if self.address == 119:
                return self.coordinator.data.get("firmware_version")
            return self.coordinator.data["input"].get(self.address)
        return self.coordinator.data["holding"].get(self.address)
