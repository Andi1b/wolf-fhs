"""Sensors for WOLF FHS."""
from homeassistant.components.sensor import (
    SensorDeviceClass, SensorEntity, SensorStateClass,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

SENSORS = [
    ("t1", "Temperatur T1", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE),
    ("t2", "Speichertemperatur T2", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE),
    ("t3", "Temperatur T3", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE),
    ("firmware", "Firmware-Version", None, None),
    ("status", "Betriebsstatus Rohwert", None, None),
]

async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        WolfFHSSensor(coordinator, key, name, unit, device_class)
        for key, name, unit, device_class in SENSORS
    )

class WolfFHSSensor(CoordinatorEntity, SensorEntity):
    """A WOLF FHS sensor."""

    def __init__(self, coordinator, key, name, unit, device_class):
        super().__init__(coordinator)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.slave}_{key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        self._attr_has_entity_name = True
        if device_class == SensorDeviceClass.TEMPERATURE:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key) if self.coordinator.data else None
