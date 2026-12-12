"""FHS coordinator using the shared serialized WOLF gateway."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .gateway import GatewayConnection, read_register
from .fhs_registers import HOLDING_REGISTERS, INPUT_REGISTERS

_LOGGER = logging.getLogger(__name__)


class WolfFHSCoordinator(DataUpdateCoordinator):
    """Poll the documented FHS registers through the shared gateway."""

    def __init__(self, hass, entry, gateway: GatewayConnection) -> None:
        self.config_entry = entry
        self.gateway = gateway
        self.host = entry.data["host"]
        self.port = entry.data["port"]
        self.slave = entry.data["slave"]
        self.device_type = "fhs"
        interval = int(entry.options.get("scan_interval", entry.data.get("scan_interval", 30)))
        super().__init__(
            hass,
            _LOGGER,
            name=f"WOLF FHS-280 ({self.slave})",
            update_interval=timedelta(seconds=interval),
        )

    async def _read_one(self, address: int, table: str) -> int:
        try:
            return await read_register(
                self.gateway, table=table, address=address, slave=self.slave
            )
        except Exception as err:
            raise UpdateFailed(
                f"FHS Register {address} ({table}) nicht lesbar: {err}"
            ) from err

    async def _async_update_data(self):
        data = {"input": {}, "holding": {}}
        for table, addresses in (
            ("input", INPUT_REGISTERS),
            ("holding", HOLDING_REGISTERS),
        ):
            for address in addresses:
                try:
                    data[table][address] = await self._read_one(address, table)
                except UpdateFailed as err:
                    _LOGGER.warning("FHS Slave %s: %s", self.slave, err)

        for address in (7, 8, 19):
            if address in data["input"]:
                data["input"][address] /= 10
        if 15 in data["input"]:
            data["input"][15] /= 100
        if 119 in data["input"]:
            data["firmware_version"] = data["input"][119] / 10

        if not data["input"] and not data["holding"]:
            raise UpdateFailed("Keine dokumentierten FHS-Register konnten gelesen werden")
        return data

    async def async_write(self, address: int, value: int) -> None:
        """Write an allowed holding register, then verify by reading it back."""
        definition = HOLDING_REGISTERS.get(address)
        if definition is None or address not in {a for a in HOLDING_REGISTERS if a not in {26, 29, 114, 115, 116, 117}}:
            raise ValueError(f"FHS Register {address} ist nicht zum Schreiben freigegeben")
        _key, _name, minimum, maximum, _unit, writable = definition
        if not writable or not minimum <= value <= maximum:
            raise ValueError(f"FHS Register {address}: Wert außerhalb des erlaubten Bereichs")
        from .gateway import write_register

        await write_register(
            self.gateway, address=address, value=value, slave=self.slave
        )
        actual = await read_register(
            self.gateway, table="holding", address=address, slave=self.slave
        )
        if actual != value:
            raise ValueError(
                f"FHS Register {address}: Rücklesewert {actual} entspricht nicht {value}"
            )
        await self.async_request_refresh()
