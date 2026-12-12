"""Polling coordinator for WOLF FHS."""
from datetime import timedelta
import logging

from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pymodbus.client import AsyncModbusTcpClient

from .const import (
    CONF_SCAN_INTERVAL, CONF_SLAVE, DEFAULT_PORT, DEFAULT_SCAN_INTERVAL,
    DOMAIN, HOLDING_REGISTERS,
)

_LOGGER = logging.getLogger(__name__)


class WolfFHSCoordinator(DataUpdateCoordinator):
    """Read documented WOLF FHS registers."""

    def __init__(self, hass, entry):
        self.host = entry.data[CONF_HOST]
        self.port = entry.data.get(CONF_PORT, DEFAULT_PORT)
        self.slave = entry.data[CONF_SLAVE]
        interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        self.client = AsyncModbusTcpClient(host=self.host, port=self.port, timeout=5)
        super().__init__(
            hass, _LOGGER, name=DOMAIN,
            update_interval=timedelta(seconds=interval),
        )

    async def _read_one(self, address, table="input"):
        if table == "input":
            result = await self.client.read_input_registers(
                address=address, count=1, device_id=self.slave
            )
        else:
            result = await self.client.read_holding_registers(
                address=address, count=1, device_id=self.slave
            )
        if result.isError() or not getattr(result, "registers", None) or len(result.registers) != 1:
            raise UpdateFailed(f"Keine gültige Modbus-Antwort für {table} Register {address}: {result}")
        return result.registers[0]

    async def _async_update_data(self):
        try:
            if not self.client.connected:
                await self.client.connect()
            if not self.client.connected:
                raise UpdateFailed("Verbindung zum Modbus-Gateway fehlgeschlagen")

            data = {"input": {}, "holding": {}}
            # Individual reads avoid crossing undocumented gaps and isolate unsupported addresses.
            from .const import INPUT_REGISTERS
            for address in INPUT_REGISTERS:
                data["input"][address] = await self._read_one(address, "input")
            for address in HOLDING_REGISTERS:
                data["holding"][address] = await self._read_one(address, "holding")

            # Scaled input values from WOLF documentation (decimal factor 1).
            for address in (7, 8, 19):
                data["input"][address] = data["input"][address] / 10
            data["firmware_version"] = data["input"][119] / 10
            return data
        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Fehler bei der Modbus-Kommunikation: {err}") from err
