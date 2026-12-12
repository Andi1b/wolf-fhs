"""Constants for the WOLF FHS integration."""
from datetime import timedelta

DOMAIN = "wolf_fhs"
CONF_SLAVE = "slave"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_PORT = 502
DEFAULT_SLAVE = 21
DEFAULT_SCAN_INTERVAL = 30
MIN_SCAN_INTERVAL = 10

PLATFORMS = ["sensor", "binary_sensor"]
UPDATE_INTERVAL = timedelta(seconds=DEFAULT_SCAN_INTERVAL)

# WOLF FHS-280 M2/M3 input registers, read using Modbus function code 4.
REG_T1 = 7
REG_T2 = 8
REG_COMPRESSOR = 9
REG_ELECTRIC_HEATER = 10
REG_BOILER = 11
REG_SOLENOID = 12
REG_CAPACITOR = 13
REG_FAN = 14
REG_STATUS = 16
REG_ALARM = 18
REG_T3 = 19
REG_FIRMWARE = 119
