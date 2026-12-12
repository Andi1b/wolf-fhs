"""Binary sensors derived from documented WOLF input registers."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


BINARY_SENSORS = {
    0: ("Druckschalter", None),
    1: ("PV-Eingang", None),
    9: ("Verdichter", BinarySensorDeviceClass.RUNNING),
    10: ("Elektroheizung", BinarySensorDeviceClass.HEAT),
    11: ("Kesselrelais", None),
    12: ("Magnetventil", None),
    13: ("Kondensatorrelais", None),
    14: ("Ventilator", None),
}


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        WolfFHSBinarySensor(coordinator, address, name, device_class)
        for address, (name, device_class) in BINARY_SENSORS.items()
    )
    async_add_entities([WolfFHSAlarmBinarySensor(coordinator)])


class WolfFHSBinarySensor(CoordinatorEntity, BinarySensorEntity):
    def __init__(self, coordinator, address, name, device_class):
        super().__init__(coordinator)
        self.address = address
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.slave}_input_binary_{address}"
        self._attr_device_class = device_class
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
