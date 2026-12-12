"""Shared Modbus TCP connection for all WOLF devices on one RS485 gateway."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

from pymodbus.client import AsyncModbusTcpClient


@dataclass(slots=True)
class GatewayConnection:
    """One physical TCP connection and one serialized RS485 request lock."""

    host: str
    port: int
    client: AsyncModbusTcpClient
    lock: asyncio.Lock
    references: int = 0

    @classmethod
    def create(cls, host: str, port: int) -> "GatewayConnection":
        return cls(
            host=host,
            port=port,
            client=AsyncModbusTcpClient(host=host, port=port, timeout=5),
            lock=asyncio.Lock(),
        )

    async def connect_locked(self) -> None:
        """Connect while the caller owns the shared lock."""
        if self.client.connected:
            return
        await self.client.connect()
        if not self.client.connected:
            raise ConnectionError(
                f"Modbus-Gateway {self.host}:{self.port} nicht erreichbar"
            )

    async def close_if_unused(self) -> None:
        """Close the socket only after the final device releases the gateway."""
        async with self.lock:
            if self.references == 0:
                self.client.close()


class GatewayLease:
    """Reference-counted lease held by one configured WOLF device."""

    def __init__(self, gateway: GatewayConnection) -> None:
        self.gateway = gateway
        self._released = False
        gateway.references += 1

    async def release(self) -> None:
        if self._released:
            return
        self._released = True
        self.gateway.references = max(0, self.gateway.references - 1)
        await self.gateway.close_if_unused()


def get_gateway(hass: Any, host: str, port: int) -> GatewayConnection:
    """Return the shared connection object for a gateway endpoint."""
    gateways = hass.data.setdefault("wolf_modbus_gateways", {})
    key = (host, port)
    gateway = gateways.get(key)
    if gateway is None:
        gateway = GatewayConnection.create(host, port)
        gateways[key] = gateway
    return gateway


async def read_register(
    gateway: GatewayConnection,
    *,
    table: str,
    address: int,
    slave: int,
) -> int:
    """Perform one serialized register read for either WOLF device."""
    async with gateway.lock:
        await gateway.connect_locked()
        function_code = 4 if table == "input" else 3
        if table == "input":
            result = await gateway.client.read_input_registers(
                address=address, count=1, device_id=slave
            )
        else:
            result = await gateway.client.read_holding_registers(
                address=address, count=1, device_id=slave
            )
        if result.isError() or len(getattr(result, "registers", ())) != 1:
            raise IOError(
                f"Ungültige Modbus-Antwort FC{function_code}, Register {address}"
            )
        return result.registers[0]


async def write_register(
    gateway: GatewayConnection,
    *,
    address: int,
    value: int,
    slave: int,
) -> None:
    """Perform one serialized FC06 write for a WOLF device."""
    async with gateway.lock:
        await gateway.connect_locked()
        result = await gateway.client.write_register(
            address=address, value=value, device_id=slave
        )
        if result.isError():
            raise IOError(f"Modbus-Schreibfehler Register {address}: {result}")
