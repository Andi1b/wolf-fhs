# WOLF FHS-280 – Home Assistant

Custom Home Assistant integration for WOLF FHS-280-S / WOLF FHS-280-HE using Modbus TCP via an RS485-to-Ethernet gateway.

## Register coverage

Reads all documented M3 Input Registers (FC04) and Holding Registers (FC03), including RTC registers. Register reads are issued individually to avoid crossing undocumented address gaps.

Intentionally excluded entirely: Holding Register 26 (Defrost), Holding Register 29 (Fan type), and Holding Registers 114–117 (Modbus communication settings / write-enable).

## Write access

Writable number entities for documented Holding Registers are always created and enabled in Home Assistant. Writes use Modbus FC06. Values are checked against the documented numeric bounds. The excluded registers are not exposed and are hard-blocked in the write implementation.

**Device-side limitation:** The FHS must itself permit Modbus writes. If the service menu is set to **Only RD**, the integration will still show the write entities, but the heat pump will reject write requests. This integration does not change the device's Modbus write-protection setting.

Some WOLF table entries contain inconsistent enumeration information (notably FanCon and Language); verify the device variant and current values before writing.

## Installation through HACS

1. HACS → Integrations → three-dot menu → Custom repositories.
2. Add `https://github.com/Andi1b/wolf-fhs` as an Integration.
3. Install **WOLF FHS-280**, restart Home Assistant, then add it under Settings → Devices & services.

## Connection defaults

- Gateway TCP port: 502
- Default slave ID: 21
- Default polling interval: 30 seconds
- Serial bus: 19200 baud, 8 data bits, even parity, 1 stop bit.

The gateway IP, TCP port, slave ID and polling interval are configurable.

## Source

WOLF FHS-280 M3 operating instructions, document 9149553_202405, section 9.4 (Modbus parameters).
