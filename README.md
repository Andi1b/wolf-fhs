# WOLF FHS-280 – Home Assistant

Custom Home Assistant integration for WOLF FHS-280-S / WOLF FHS-280-HE using Modbus TCP via an RS485-to-Ethernet gateway.

## Register coverage

Reads all documented M3 Input Registers (FC04) and Holding Registers (FC03), including RTC registers. Register reads are issued individually to avoid crossing undocumented address gaps.

Intentionally excluded entirely: Holding Register 26 (Defrost), Holding Register 29 (Fan type), and Holding Registers 114–117 (Modbus communication settings / write-enable).

## Write access

Write entities are disabled by default. Enable them explicitly in the integration options under **Allow Modbus writes**. Documented Holding Registers with documented numeric limits are exposed using FC06. The excluded registers are also hard-blocked in the write implementation.

Keep the appliance in **Only RD** mode during read-only discovery and validation. Enabling writes in Home Assistant does not override the appliance's own Only RD protection. Do not change the appliance's Modbus write-enable setting as part of normal setup.

The WOLF M3 table contains inconsistencies for a few enum values (notably FanCon and Language). Numeric limits are kept conservative; verify device variant and live values before writing.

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
