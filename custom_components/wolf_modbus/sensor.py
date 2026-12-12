"""Sensor platform for WOLF FHS and CWL appliances."""
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfTemperature
from .cwl_entities import WolfCwlEntity, entity_specs

async def async_setup_entry(hass, entry, async_add_entities):
    runtime = entry.runtime_data
    if runtime["device_type"] == "fhs":
        from .fhs_registers import HOLDING_REGISTERS, INPUT_REGISTERS
        coordinator = runtime["coordinator"]
        entities = []
        for address, (key, name) in INPUT_REGISTERS.items():
            entities.append(WolfFHSRegisterSensor(coordinator, "input", address, key, name))
        for address, (key, name, _minimum, _maximum, unit, _writable) in HOLDING_REGISTERS.items():
            entities.append(WolfFHSRegisterSensor(coordinator, "holding", address, key, name, unit))
        async_add_entities(entities)
        return
    async_add_entities(WolfCwlSensor(entry, spec) for spec in entity_specs() if spec["platform"] == "sensor")

class WolfCwlSensor(WolfCwlEntity, SensorEntity):
    def __init__(self, entry, spec):
        super().__init__(entry, spec)
        register = spec["register"]
        self._attr_native_unit_of_measurement = spec["unit"]
        if spec["unit"] == "°C":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif getattr(register, "codec", None) in {"u16", "s16", "scaled_u16", "scaled_s16"} and getattr(register, "poll", None) != "static":
            self._attr_state_class = SensorStateClass.MEASUREMENT
    @property
    def native_value(self):
        value = self.coordinator.controller.get_value(self.spec["key"])
        return ",".join(map(str, value)) if isinstance(value, list) else value

class WolfFHSRegisterSensor(SensorEntity):
    def __init__(self, coordinator, table, address, key, name, unit=None):
        from homeassistant.helpers.update_coordinator import CoordinatorEntity
        CoordinatorEntity.__init__(self, coordinator)
        self.table, self.address = table, address
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.slave}_{table}_{address}"
        self._attr_has_entity_name = True
        self._attr_native_unit_of_measurement = unit
        if key in ("T1", "T2", "T3") or unit == "°C":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_extra_state_attributes = {"modbus_table": "FC04" if table == "input" else "FC03", "modbus_address": address}
    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        if self.table == "input":
            return self.coordinator.data.get("firmware_version") if self.address == 119 else self.coordinator.data["input"].get(self.address)
        return self.coordinator.data["holding"].get(self.address)
