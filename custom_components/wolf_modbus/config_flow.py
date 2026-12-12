"""Single, device-aware config flow for WOLF CWL and FHS appliances."""
from __future__ import annotations
import copy
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from pymodbus.client import AsyncModbusTcpClient
from wolf_325 import DEFAULT_CONFIG, WolfCWL2, CommunicationError, WolfError
from .const import CONF_DEVICE_TYPE, CONF_SLAVE, DEFAULT_CWL_SLAVE, DEFAULT_FHS_SLAVE, DEFAULT_HOST, DEFAULT_PORT, DEFAULT_SCAN_INTERVAL, DEVICE_CWL, DEVICE_FHS, DOMAIN, MIN_SCAN_INTERVAL

class WolfModbusConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            self.context["device_type"] = user_input[CONF_DEVICE_TYPE]
            return await self.async_step_connection()
        schema = vol.Schema({
            vol.Required(CONF_DEVICE_TYPE, default=DEVICE_CWL): vol.In({
                DEVICE_CWL: "WOLF CWL-2-400",
                DEVICE_FHS: "WOLF FHS-280",
            })
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_connection(self, user_input=None):
        errors = {}
        device_type = self.context[CONF_DEVICE_TYPE]
        if user_input is not None:
            slave = user_input[CONF_SLAVE]
            if device_type == DEVICE_FHS:
                client = AsyncModbusTcpClient(host=user_input[CONF_HOST], port=user_input[CONF_PORT], timeout=4)
                try:
                    await client.connect()
                    if not client.connected:
                        errors["base"] = "cannot_connect"
                    else:
                        result = await client.read_input_registers(address=119, count=1, device_id=slave)
                        if result.isError() or len(getattr(result, "registers", ())) != 1:
                            errors["base"] = "invalid_device"
                except Exception:
                    errors["base"] = "cannot_connect"
                finally:
                    client.close()
            else:
                config = copy.deepcopy(DEFAULT_CONFIG)
                config["connection"].update({
                    "host": user_input[CONF_HOST], "port": user_input[CONF_PORT],
                    "device_id": slave, "transport": "modbus_tcp",
                })
                config["persistence"].update({
                    "restore_on_startup": False, "restore_on_reconnect": False,
                    "enforce_desired_state": False,
                })
                config["profiles_dir"] = None
                config["state_file"] = None
                controller = WolfCWL2.from_config(config)
                try:
                    await controller.start(restore=False, background=False, read_only=True, initial_poll=False)
                    serial = await controller.refresh("serial_number")
                    appliance_type = await controller.refresh("appliance_type")
                    if not isinstance(serial, str) or len(serial) != 12 or not serial.isdigit() or set(serial) == {"0"}:
                        errors["base"] = "invalid_device"
                    elif not isinstance(appliance_type, int) or isinstance(appliance_type, bool):
                        errors["base"] = "invalid_device"
                except (CommunicationError, WolfError, Exception):
                    errors["base"] = "cannot_connect"
                finally:
                    await controller.stop()
            if not errors:
                await self.async_set_unique_id(f'{user_input[CONF_HOST]}_{user_input[CONF_PORT]}_{slave}')
                self._abort_if_unique_id_configured()
                title = "WOLF CWL-2-400" if device_type == DEVICE_CWL else "WOLF FHS-280"
                data = {**user_input, CONF_DEVICE_TYPE: device_type}
                return self.async_create_entry(title=f"{title} ({user_input[CONF_HOST]})", data=data)

        default_slave = DEFAULT_CWL_SLAVE if device_type == DEVICE_CWL else DEFAULT_FHS_SLAVE
        schema = vol.Schema({
            vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
            vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            vol.Required(CONF_SLAVE, default=default_slave): vol.All(vol.Coerce(int), vol.Range(min=1, max=247)),
            vol.Required("scan_interval", default=DEFAULT_SCAN_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=600)),
        })
        return self.async_show_form(step_id="connection", data_schema=schema, errors=errors)

    @staticmethod
    def async_get_options_flow(config_entry):
        return WolfModbusOptionsFlow(config_entry)

class WolfModbusOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self._config_entry = config_entry
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        schema = vol.Schema({
            vol.Required("scan_interval", default=self._config_entry.options.get(
                "scan_interval", self._config_entry.data.get("scan_interval", DEFAULT_SCAN_INTERVAL)
            )): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=600))
        })
        return self.async_show_form(step_id="init", data_schema=schema)
