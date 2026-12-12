"""Sensor entities for the FHS device in the unified WOLF integration."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfElectricPotential, UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .fhs_registers import HOLDING_REGISTERS, INPUT_REGISTERS


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data["coordinator"]
    entities = []
    for address, (key, name) in INPUT_REGISTERS.items():
        entities.append(WolfFHSRegisterSensor(coordinator, "input", address, key, name))
    for address, (key, name, _minimum, _maximum, unit, _writable) in HOLDING_REGISTERS.items():
        entities.append(WolfFHSRegisterSensor(coordinator, "holding", address, key, name, unit))
    async_add_entities(entities)


class WolfFHSRegisterSensor(CoordinatorEntity, SensorEntity):
    """Raw or scaled FHS register value."""

    def __init__(self, coordinator, table, address, key, name, unit=None):
        super().__init__(coordinator)
        self.table = table
        self.address = address
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.slave}_{table}_{address}"
        self._attr_has_entity_name = True
        self._attr_native_unit_of_measurement = unit
        if key in ("T1", "T2", "T3") or unit == "°C":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif table == "input" and address == 15:
            self._attr_native_unit_of_measurement = UnitOfElectricPotential.VOLT
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif unit in ("%", "Tage"):
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_extra_state_attributes = {
            "modbus_table": "FC04" if table == "input" else "FC03",
            "modbus_address": address,
        }

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        if self.table == "input":
            if self.address == 119:
                return self.coordinator.data.get("firmware_version")
            return self.coordinator.data["input"].get(self.address)
        return self.coordinator.data["holding"].get(self.address)
