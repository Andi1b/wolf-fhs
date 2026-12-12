"""Polling coordinator for WOLF FHS."""
from datetime import timedelta
import logging

from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pymodbus.client import AsyncModbusTcpClient

from .const import (
    CONF_SCAN_INTERVAL, CONF_SLAVE, DEFAULT_PORT, DEFAULT_SCAN_INTERVAL,
    DOMAIN, HOLDING_REGISTERS, INPUT_REGISTERS,
)

_LOGGER = logging.getLogger(__name__)


class WolfFHSCoordinator(DataUpdateCoordinator):
    """Read documented WOLF FHS registers."""

    def __init__(self, hass, entry):
        self.config_entry = entry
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
            # Continue after an unsupported address so one firmware difference
            # does not suppress every other documented sensor.
            for table, addresses in (("input", INPUT_REGISTERS), ("holding", HOLDING_REGISTERS)):
                for address in addresses:
                    try:
                        data[table][address] = await self._read_one(address, table)
                    except UpdateFailed as err:
                        _LOGGER.warning("WOLF FHS: Register %s FC%s nicht lesbar: %s",
                                        address, "04" if table == "input" else "03", err)

            for address in (7, 8, 19):
                if address in data["input"]:
                    data["input"][address] = data["input"][address] / 10
            if 15 in data["input"]:
                data["input"][15] = data["input"][15] / 100
            if 119 in data["input"]:
                data["firmware_version"] = data["input"][119] / 10
            if not data["input"] and not data["holding"]:
                raise UpdateFailed("Keine dokumentierten Register konnten gelesen werden")
            return data
        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Fehler bei der Modbus-Kommunikation: {err}") from err
