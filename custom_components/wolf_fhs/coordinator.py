"""Polling coordinator for WOLF FHS."""
from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pymodbus.client import AsyncModbusTcpClient

from .const import CONF_SCAN_INTERVAL, CONF_SLAVE, DEFAULT_PORT, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class WolfFHSCoordinator(DataUpdateCoordinator):
    """Read-only Modbus coordinator."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.host = entry.data[CONF_HOST]
        self.port = entry.data.get(CONF_PORT, DEFAULT_PORT)
        self.slave = entry.data[CONF_SLAVE]
        interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        self.client = AsyncModbusTcpClient(
            host=self.host, port=self.port, timeout=5
        )
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
        )

    async def _async_update_data(self):
        """Read input registers only; the integration never writes to the device."""
        try:
            if not self.client.connected:
                await self.client.connect()
            if not self.client.connected:
                raise UpdateFailed("Verbindung zum Modbus-Gateway fehlgeschlagen")

            # Input register block 7..19 (13 registers).
            block = await self.client.read_input_registers(
                address=7, count=13, device_id=self.slave
            )
            if (
                block.isError()
                or not getattr(block, "registers", None)
                or len(block.registers) != 13
            ):
                raise UpdateFailed(f"Ungültige Modbus-Antwort Register 7–19: {block}")

            firmware = await self.client.read_input_registers(
                address=119, count=1, device_id=self.slave
            )
            if (
                firmware.isError()
                or not getattr(firmware, "registers", None)
                or len(firmware.registers) != 1
            ):
                raise UpdateFailed(f"Ungültige Modbus-Antwort Firmware-Register: {firmware}")

            values = block.registers
            return {
                "t1": values[0] / 10,
                "t2": values[1] / 10,
                "compressor": bool(values[2]),
                "electric_heater": bool(values[3]),
                "boiler": bool(values[4]),
                "solenoid": bool(values[5]),
                "capacitor": bool(values[6]),
                "fan": bool(values[7]),
                "status": values[9],
                "alarm": bool(values[11]),
                "t3": values[12] / 10,
                "firmware": firmware.registers[0] / 10,
            }
        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Fehler bei der Modbus-Kommunikation: {err}") from err
