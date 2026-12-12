"""One serialized Modbus TCP connection shared by all configured WOLF devices."""
from __future__ import annotations
import asyncio
from dataclasses import dataclass
from typing import Any
from pymodbus.client import AsyncModbusTcpClient

@dataclass(slots=True)
class GatewayConnection:
    """Own one TCP client and one lock for the downstream RS485 bus."""
    host: str
    port: int
    client: AsyncModbusTcpClient
    lock: asyncio.Lock
    references: int = 0
    @classmethod
    def create(cls, host: str, port: int):
        return cls(host, port, AsyncModbusTcpClient(host=host, port=port, timeout=5), asyncio.Lock())
    async def connect_locked(self):
        if self.client.connected:
            return
        await self.client.connect()
        if not self.client.connected:
            raise ConnectionError(f"Modbus-Gateway {self.host}:{self.port} nicht erreichbar")

class GatewayLease:
    """Reference-counted claim on a shared gateway."""
    def __init__(self, gateway):
        self.gateway = gateway
        self._released = False
        gateway.references += 1
    async def release(self, hass: Any):
        if self._released:
            return
        self._released = True
        self.gateway.references = max(0, self.gateway.references - 1)
        if self.gateway.references == 0:
            async with self.gateway.lock:
                self.gateway.client.close()
            gateways = hass.data.get("wolf_modbus_gateways", {})
            if gateways.get((self.gateway.host, self.gateway.port)) is self.gateway:
                gateways.pop((self.gateway.host, self.gateway.port), None)

def get_gateway(hass: Any, host: str, port: int):
    gateways = hass.data.setdefault("wolf_modbus_gateways", {})
    key = (host, port)
    if key not in gateways:
        gateways[key] = GatewayConnection.create(host, port)
    return gateways[key]

async def read_register(gateway, *, table: str, address: int, slave: int) -> int:
    async with gateway.lock:
        await gateway.connect_locked()
        method = gateway.client.read_input_registers if table == "input" else gateway.client.read_holding_registers
        result = await method(address=address, count=1, device_id=slave)
        if result.isError() or len(getattr(result, "registers", ())) != 1:
            raise IOError(f"Ungültige Modbus-Antwort FC{4 if table == 'input' else 3}, Register {address}: {result}")
        return result.registers[0]

async def write_register(gateway, *, address: int, value: int, slave: int):
    async with gateway.lock:
        await gateway.connect_locked()
        result = await gateway.client.write_register(address=address, value=value, device_id=slave)
        if result.isError():
            raise IOError(f"Modbus-Schreibfehler Register {address}: {result}")
