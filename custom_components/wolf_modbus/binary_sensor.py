"""FHS binary sensors; CWL state bits remain available in the register catalogue."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .fhs_registers import BINARY_SENSORS
async def async_setup_entry(hass, entry, async_add_entities):
    runtime = entry.runtime_data
    if runtime["device_type"] != "fhs":
        return
    coordinator = runtime["coordinator"]
    async_add_entities([WolfFHSBinarySensor(coordinator, address, name, device_class) for address, (name, device_class) in BINARY_SENSORS.items()] + [WolfFHSAlarmBinarySensor(coordinator)])
class WolfFHSBinarySensor(CoordinatorEntity, BinarySensorEntity):
    def __init__(self, coordinator, address, name, device_class):
        super().__init__(coordinator)
        self.address = address
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.slave}_input_binary_{address}"
        self._attr_device_class = {"running": BinarySensorDeviceClass.RUNNING, "heat": BinarySensorDeviceClass.HEAT}.get(device_class)
        self._attr_has_entity_name = True
    @property
    def is_on(self):
        return bool(self.coordinator.data["input"].get(self.address, 0))
class WolfFHSAlarmBinarySensor(CoordinatorEntity, BinarySensorEntity):
    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_name = "Störung"
        self._attr_unique_id = f"{coordinator.slave}_input_alarm_18"
        self._attr_device_class = BinarySensorDeviceClass.PROBLEM
        self._attr_has_entity_name = True
    @property
    def is_on(self):
        return bool(self.coordinator.data["input"].get(18, 0))
