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
    WRITABLE_REGISTERS,
)

_LOGGER = logging.getLogger(__name__)

# Contiguous documented ranges only. This avoids dozens of single-register
# round trips while deliberately skipping undocumented address gaps.
INPUT_BLOCKS = ((0, 2), (7, 13), (119, 1))
HOLDING_BLOCKS = ((4, 20), (25, 9), (103, 7), (114, 4))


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
            config_entry=entry,
            name="WOLF Brauchwasser Wärmepumpe",
            update_interval=timedelta(seconds=interval),
        )

    async def _ensure_connected(self):
        if not self.client.connected:
            await self.client.connect()
        if not self.client.connected:
            raise UpdateFailed("Verbindung zum Modbus-Gateway fehlgeschlagen")

    async def _read_one(self, address, table):
        """Read one holding register for write read-back verification."""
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

    async def _read_block(self, table, address, count):
        """Read a contiguous documented range and validate the response."""
        if table == "input":
            result = await self.client.read_input_registers(
                address=address, count=count, device_id=self.slave
            )
        else:
            result = await self.client.read_holding_registers(
                address=address, count=count, device_id=self.slave
            )
        registers = getattr(result, "registers", [])
        if result.isError() or len(registers) != count:
            raise UpdateFailed(
                f"Ungültige Antwort für {table}-Registerblock "
                f"{address} bis {address + count - 1}: {result}"
            )
        return registers

    async def _async_update_data(self):
        try:
            async with self._io_lock:
                await self._ensure_connected()
                data = {"input": {}, "holding": {}}

                for address, count in INPUT_BLOCKS:
                    values = await self._read_block("input", address, count)
                    data["input"].update(
                        {address + offset: value for offset, value in enumerate(values)}
                    )

                for address, count in HOLDING_BLOCKS:
                    values = await self._read_block("holding", address, count)
                    data["holding"].update(
                        {address + offset: value for offset, value in enumerate(values)}
                    )

                # WOLF specifies one decimal for T1/T2/T3 and firmware.
                # The independent FHS280 implementation decodes the three
                # temperatures as signed int16, which is required for sub-zero T1.
                for address in (7, 8, 19):
                    raw = data["input"][address]
                    signed = raw - 0x10000 if raw & 0x8000 else raw
                    data["input"][address] = signed / 10

                # DA0 is specified as 1000 = 10 V and 500 = 5 V.
                data["input"][15] /= 100
                data["firmware_version"] = data["input"][119] / 10

                return data
        except Exception as err:
            # Close the transport after any failed block so the next poll
            # establishes a clean connection instead of publishing stale data.
            async with self._io_lock:
                self.client.close()
            if isinstance(err, UpdateFailed):
                raise
            raise UpdateFailed(
                f"Fehler bei der Modbus-Kommunikation: {err}"
            ) from err

    async def async_write_register(self, address: int, value: int) -> None:
        """Write whitelisted registers only if device diagnostics allow it."""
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

            # Read the safety-related settings directly from the device, not
            # from the cached 30-second polling data. Register 117 is read-only.
            # Never change this register; in Only RD mode, block writes locally.
            write_permission = await self._read_one(117, "holding")
            if write_permission != 1:
                raise ValueError(
                    "Schreibzugriff gesperrt: Die FHS meldet keine Modbus-Schreibfreigabe "
                    "(Only RD oder Freigaberegister 117 nicht freigegeben)."
                )

            # The fan type is also read immediately before model-dependent writes.
            fan_type = (
                await self._read_one(29, "holding")
                if address in (15, 16, 30, 31, 32)
                else None
            )
            if address in (15, 16, 30, 31, 32) and fan_type not in (0, 1):
                raise ValueError(
                    "Lüftertyp (Holding-Register 29) ist nicht eindeutig lesbar; "
                    "modellabhängiger Lüfterwert wird nicht geschrieben."
                )
            if address == 15:
                max_for_type = 1 if fan_type == 0 else 3
                if value > max_for_type:
                    raise ValueError(
                        f"WP-Lüfterbetrieb: Für den erkannten Lüftertyp ist maximal "
                        f"{max_for_type} zulässig."
                    )
            elif address == 16:
                max_for_type = 2 if fan_type == 0 else 3
                if value > max_for_type:
                    raise ValueError(
                        f"KWL-Lüfterbetrieb: Für den erkannten Lüftertyp ist maximal "
                        f"{max_for_type} zulässig."
                    )
            elif address in (30, 31, 32) and fan_type != 1:
                raise ValueError(
                    "EC-Lüfterstufen dürfen nur bei erkanntem EC-Lüfter (Register 29 = 1) "
                    "geschrieben werden."
                )

            result = await self.client.write_register(
                address=address, value=value, device_id=self.slave
            )
            if result.isError():
                raise UpdateFailed(
                    "Schreibzugriff durch die FHS abgelehnt. Die Einstellung Only RD "
                    "bleibt unverändert; die Integration ändert sie nicht."
                )
            actual = await self._read_one(address, "holding")
            if actual != value:
                raise UpdateFailed(
                    f"Rückleseprüfung fehlgeschlagen: Register {address} "
                    f"liefert {actual} statt {value}"
                )
        await self.async_request_refresh()

    async def async_shutdown(self):
        """Stop coordinator polling and close the Modbus connection."""
        await super().async_shutdown()
        async with self._io_lock:
            self.client.close()
