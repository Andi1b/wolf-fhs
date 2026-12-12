"""Binary sensors for WOLF FHS."""
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass, BinarySensorEntity,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

BINARY_SENSORS = [
    ("compressor", "Verdichter", BinarySensorDeviceClass.RUNNING),
    ("electric_heater", "Elektroheizung", BinarySensorDeviceClass.HEAT),
    ("boiler", "Kesselrelais", None),
    ("solenoid", "Magnetventil", None),
    ("capacitor", "Kondensatorrelais", None),
    ("fan", "Ventilator", None),
    ("alarm", "Störung", BinarySensorDeviceClass.PROBLEM),
]

async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        WolfFHSBinarySensor(coordinator, key, name, device_class)
        for key, name, device_class in BINARY_SENSORS
    )

class WolfFHSBinarySensor(CoordinatorEntity, BinarySensorEntity):
    """A WOLF FHS binary sensor."""

    def __init__(self, coordinator, key, name, device_class):
        super().__init__(coordinator)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.slave}_{key}"
        self._attr_device_class = device_class
        self._attr_has_entity_name = True

    @property
    def is_on(self):
        return self.coordinator.data.get(self.key) if self.coordinator.data else None
