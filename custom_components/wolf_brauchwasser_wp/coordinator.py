"""Polling coordinator for WOLF FHS-280."""
from datetime import timedelta
import asyncio
import logging

from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pymodbus.client import AsyncModbusTcpClient

from .const import (
    CONF_SCAN_INTERVAL,
    CONF_SLAVE,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    HOLDING_REGISTERS,
    INPUT_REGISTERS,
    WRITABLE_REGISTERS,
)

_LOGGER = logging.getLogger(__name__)


class WolfBrauchwasserCoordinator(DataUpdateCoordinator):
    """Read and safely write the documented FHS register set."""

    def __init__(self, hass, entry):
        self.host = entry.data[CONF_HOST]
        self.port = entry.data.get(CONF_PORT, DEFAULT_PORT)
        self.slave = entry.data[CONF_SLAVE]
        interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        self._io_lock = asyncio.Lock()
        self.client = AsyncModbusTcpClient(
            host=self.host,
            port=self.port,
            timeout=5,
            retries=2,
        )
        super().__init__(
            hass,
            _LOGGER,
            name="WOLF Brauchwasser Wärmepumpe",
            update_interval=timedelta(seconds=interval),
        )

    async def _ensure_connected(self):
        if not self.client.connected:
            await self.client.connect()
        if not self.client.connected:
            raise UpdateFailed("Verbindung zum Modbus-Gateway fehlgeschlagen")

    async def _read_one(self, address, table):
        if table == "input":
            result = await self.client.read_input_registers(
                address=address, count=1, device_id=self.slave
            )
        else:
            result = await self.client.read_holding_registers(
                address=address, count=1, device_id=self.slave
            )
        if result.isError() or len(getattr(result, "registers", [])) != 1:
            raise UpdateFailed(
                f"Ungültige Antwort für {table}-Register {address}: {result}"
            )
        return result.registers[0]

    async def _async_update_data(self):
        try:
            async with self._io_lock:
                await self._ensure_connected()
                data = {"input": {}, "holding": {}}
                for table, addresses in (
                    ("input", INPUT_REGISTERS),
                    ("holding", HOLDING_REGISTERS),
                ):
                    for address in addresses:
                        try:
                            data[table][address] = await self._read_one(address, table)
                        except UpdateFailed as err:
                            _LOGGER.warning(
                                "WOLF FHS Register %s (%s) nicht lesbar: %s",
                                address,
                                table,
                                err,
                            )

                for address in (7, 8, 19):
                    if address in data["input"]:
                        data["input"][address] /= 10
                if 15 in data["input"]:
                    data["input"][15] /= 100
                if 119 in data["input"]:
                    data["firmware_version"] = data["input"][119] / 10

                if not data["input"] and not data["holding"]:
                    raise UpdateFailed(
                        "Keine dokumentierten FHS-Register konnten gelesen werden"
                    )
                return data
        except UpdateFailed:
            raise
        except Exception as err:
            async with self._io_lock:
                self.client.close()
            raise UpdateFailed(
                f"Fehler bei der Modbus-Kommunikation: {err}"
            ) from err

    async def async_write_register(self, address: int, value: int) -> None:
        """Write whitelisted registers and verify the value by reading it back."""
        definition = WRITABLE_REGISTERS.get(address)
        if definition is None:
            raise ValueError(
                f"Register {address} ist nicht zum Schreiben freigegeben"
            )
        _key, _name, minimum, maximum, _unit, _writable = definition
        if not minimum <= value <= maximum:
            raise ValueError(
                f"Wert {value} liegt außerhalb {minimum} bis {maximum}"
            )

        async with self._io_lock:
            await self._ensure_connected()
            result = await self.client.write_register(
                address=address, value=value, device_id=self.slave
            )
            if result.isError():
                raise UpdateFailed(
                    "Schreibzugriff abgelehnt. Prüfe, ob die FHS auf Only RD steht."
                )
            actual = await self._read_one(address, "holding")
            if actual != value:
                raise UpdateFailed(
                    f"Rückleseprüfung fehlgeschlagen: Register {address} "
                    f"liefert {actual} statt {value}"
                )
        await self.async_request_refresh()

    async def async_shutdown(self):
        """Close the Modbus connection when the config entry is unloaded."""
        async with self._io_lock:
            self.client.close()
