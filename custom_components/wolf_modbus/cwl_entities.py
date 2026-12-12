"""Cache-backed CWL entity specifications and common identity."""
from __future__ import annotations
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from wolf_325 import REGISTERS
from wolf_325.derived_values import VIRTUAL_VALUES
from .const import DOMAIN

def platform_for(register):
    if register.key in {"filter_reset_status", "appliance_reset_status"}:
        return "button"
    if not register.writable or not register.restorable:
        return "sensor"
    if register.codec in {"bool", "standby_command"}:
        return "switch"
    if register.codec == "enum":
        return "select"
    return "number"

def entity_specs():
    specs = []
    for key, register in REGISTERS.items():
        platform = platform_for(register)
        specs.append({"key": key, "register": register, "platform": platform,
                      "name": register.description, "unit": register.unit})
    for key, definition in VIRTUAL_VALUES.items():
        specs.append({"key": key, "register": definition, "platform": "sensor",
                      "name": definition.description, "unit": definition.unit})
    return specs

class WolfCwlEntity(CoordinatorEntity):
    """Common serial identity and cache-only entity state."""
    _attr_has_entity_name = True
    def __init__(self, entry, spec):
        super().__init__(entry.runtime_data["coordinator"])
        self.spec = spec
        self._attr_name = spec["name"]
        self._attr_unique_id = f'{entry.data["host"]}_{entry.data["slave"]}_{spec["key"]}'
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f'{entry.data["host"]}_{entry.data["slave"]}')},
            manufacturer="WOLF", model="CWL-2-400", name=entry.title,
        )
        if getattr(spec["register"], "poll", None) == "static":
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
