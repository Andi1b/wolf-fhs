"""Binary sensors derived from WOLF FHS input registers."""
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BINARY_SENSORS, DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        WolfFHSBinarySensor(coordinator, address, name, device_class)
        for address, (name, device_class) in BINARY_SENSORS.items()
    ]
    entities.append(WolfFHSAlarmBinarySensor(coordinator))
    async_add_entities(entities)


class WolfFHSBinarySensor(CoordinatorEntity, BinarySensorEntity):
    def __init__(self, coordinator, address, name, device_class):
        super().__init__(coordinator)
        self.address = address
        self._attr_name = name
        self._attr_unique_id = (
            f"{coordinator.host}_{coordinator.slave}_input_binary_{address}"
        )
        self._attr_device_class = {
            "running": BinarySensorDeviceClass.RUNNING,
            "heat": BinarySensorDeviceClass.HEAT,
        }.get(device_class, device_class)
        self._attr_has_entity_name = True

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, f"{self.coordinator.host}_{self.coordinator.slave}")},
            "name": "WOLF Brauchwasser Wärmepumpe",
            "manufacturer": "WOLF",
            "model": "FHS-280",
        }

    @property
    def is_on(self):
        if not self.coordinator.data:
            return None
        return bool(self.coordinator.data["input"].get(self.address, 0))


class WolfFHSAlarmBinarySensor(CoordinatorEntity, BinarySensorEntity):
    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_name = "Störung"
        self._attr_unique_id = (
            f"{coordinator.host}_{coordinator.slave}_input_alarm_18"
        )
        self._attr_device_class = BinarySensorDeviceClass.PROBLEM
        self._attr_has_entity_name = True

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, f"{self.coordinator.host}_{self.coordinator.slave}")},
            "name": "WOLF Brauchwasser Wärmepumpe",
            "manufacturer": "WOLF",
            "model": "FHS-280",
        }

    @property
    def is_on(self):
        if not self.coordinator.data:
            return None
        return bool(self.coordinator.data["input"].get(18, 0))
