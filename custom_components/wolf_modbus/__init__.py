"""Unified Home Assistant integration for WOLF CWL and FHS appliances."""
from __future__ import annotations
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from .const import DEVICE_CWL, DEVICE_FHS, DOMAIN, PLATFORMS
from .cwl_controller import SharedTransportWolfCWL2
from .cwl_coordinator import WolfCWLCoordinator
from .fhs_coordinator import WolfFHSCoordinator
from .gateway import GatewayLease, get_gateway

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    hass.data.setdefault("wolf_modbus_gateways", {})
    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    host, port, slave = entry.data["host"], int(entry.data["port"]), int(entry.data["slave"])
    gateway = get_gateway(hass, host, port)
    lease = GatewayLease(gateway)
    device_type = entry.data["device_type"]
    try:
        if device_type == DEVICE_FHS:
            coordinator = WolfFHSCoordinator(hass, entry, gateway)
            await coordinator.async_config_entry_first_refresh()
            runtime = {"coordinator": coordinator, "gateway": gateway, "lease": lease, "device_type": DEVICE_FHS}
        elif device_type == DEVICE_CWL:
            controller = SharedTransportWolfCWL2.create(gateway, host, port, slave)
            await controller.start(restore=False, background=False, read_only=False, initial_poll=False)
            coordinator = WolfCWLCoordinator(hass, entry, controller)
            try:
                await coordinator.async_config_entry_first_refresh()
                serial = controller.get_value("serial_number")
                if not isinstance(serial, str) or not serial:
                    raise ConfigEntryNotReady("CWL-Identität konnte nicht gelesen werden")
            except Exception:
                await controller.stop()
                raise
            runtime = {"coordinator": coordinator, "controller": controller, "gateway": gateway, "lease": lease, "device_type": DEVICE_CWL}
        else:
            raise ConfigEntryNotReady(f"Unbekannter WOLF-Gerätetyp: {device_type}")
    except Exception as err:
        await lease.release(hass)
        if isinstance(err, ConfigEntryNotReady):
            raise
        raise ConfigEntryNotReady(f"WOLF-Gerät {host}:{port}, Slave {slave} nicht erreichbar: {err}") from err
    entry.runtime_data = runtime
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    return True

async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    runtime = entry.runtime_data
    coordinator = runtime["coordinator"]
    await coordinator.async_shutdown()
    if runtime["device_type"] == DEVICE_CWL:
        await runtime["controller"].stop()
    await runtime["lease"].release(hass)
    return True
