# WOLF FHS-280 – Home Assistant

Custom Home Assistant integration for WOLF FHS-280-S / WOLF FHS-280-HE hot-water heat pumps using Modbus TCP via an RS485-to-Ethernet gateway.

## Current status

Initial read-only implementation. It reads temperature registers T1/T2/T3, documented relay states, alarm state, status raw value and firmware register. No Modbus write operations or control entities are implemented.

## Installation through HACS

1. HACS → Integrations → three-dot menu → Custom repositories.
2. Add `https://github.com/Andi1b/wolf-fhs` as an Integration.
3. Install **WOLF FHS-280**, restart Home Assistant, then add it under Settings → Devices & services.

## Connection

- Gateway TCP port: 502
- Default slave ID: 21
- Default polling interval: 30 seconds
- Serial bus settings documented for FHS: 19200 baud, 8 data bits, even parity, 1 stop bit.

The gateway IP, TCP port, slave ID and polling interval are configurable.

## Safety and limitations

This release is read-only. It does not change the appliance's Modbus write-enable setting or operating parameters. Register definitions are based on WOLF FHS-280 M2/M3 documentation and still require validation against the installed firmware and live device responses.

If another WOLF device shares the same RS485 gateway, independent Modbus clients may contend for the serial bus. Use conservative polling intervals and verify stability.

The integration has not yet been validated against the physical appliance.
