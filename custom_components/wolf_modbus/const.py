"""Constants for the unified WOLF Modbus integration."""

from homeassistant.const import Platform

DOMAIN = "wolf_modbus"
CONF_DEVICE_TYPE = "device_type"
CONF_SLAVE = "slave"
CONF_SCAN_INTERVAL = "scan_interval"

DEVICE_CWL = "cwl"
DEVICE_FHS = "fhs"
DEFAULT_HOST = "192.168.1.48"
DEFAULT_PORT = 502
DEFAULT_CWL_SLAVE = 20
DEFAULT_FHS_SLAVE = 21
DEFAULT_SCAN_INTERVAL = 30
MIN_SCAN_INTERVAL = 5

PLATFORMS = (
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.BUTTON,
)
