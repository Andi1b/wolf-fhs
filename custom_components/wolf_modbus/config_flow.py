"""Single config flow for WOLF CWL and FHS devices."""
from __future__ import annotations
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from pymodbus.client import AsyncModbusTcpClient
from .const import CONF_DEVICE_TYPE, CONF_SLAVE, DEFAULT_CWL_SLAVE, DEFAULT_FHS_SLAVE, DEFAULT_HOST, DEFAULT_PORT, DEFAULT_SCAN_INTERVAL, DEVICE_CWL, DEVICE_FHS, DOMAIN, MIN_SCAN_INTERVAL

class WolfModbusConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            device_type, slave = user_input[CONF_DEVICE_TYPE], user_input[CONF_SLAVE]
            client = AsyncModbusTcpClient(host=user_input[CONF_HOST], port=user_input[CONF_PORT], timeout=4)
            try:
                await client.connect()
                if not client.connected:
                    errors["base"] = "cannot_connect"
                elif device_type == DEVICE_FHS:
                    result = await client.read_input_registers(address=119, count=1, device_id=slave)
                    if result.isError() or len(getattr(result, "registers", ())) != 1:
                        errors["base"] = "invalid_device"
                else:
                    result = await client.read_input_registers(address=0, count=1, device_id=slave)
                    if result.isError() or len(getattr(result, "registers", ())) != 1:
                        errors["base"] = "invalid_device"
                if not errors:
                    await self.async_set_unique_id(f'{user_input[CONF_HOST]}_{user_input[CONF_PORT]}_{slave}')
                    self._abort_if_unique_id_configured()
                    title = "WOLF CWL-2-400" if device_type == DEVICE_CWL else "WOLF FHS-280"
                    return self.async_create_entry(title=f"{title} ({user_input[CONF_HOST]})", data=user_input)
            except Exception:
                errors["base"] = "cannot_connect"
            finally:
                client.close()
        schema = vol.Schema({
            vol.Required(CONF_DEVICE_TYPE, default=DEVICE_CWL): vol.In({DEVICE_CWL: "CWL-2-400", DEVICE_FHS: "FHS-280"}),
            vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
            vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            vol.Required(CONF_SLAVE, default=DEFAULT_CWL_SLAVE): vol.All(vol.Coerce(int), vol.Range(min=1, max=247)),
            vol.Required("scan_interval", default=DEFAULT_SCAN_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=600)),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
    @staticmethod
    def async_get_options_flow(config_entry):
        return WolfModbusOptionsFlow(config_entry)

class WolfModbusOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self._config_entry = config_entry
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        schema = vol.Schema({vol.Required("scan_interval", default=self._config_entry.options.get("scan_interval", self._config_entry.data.get("scan_interval", DEFAULT_SCAN_INTERVAL))): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=600))})
        return self.async_show_form(step_id="init", data_schema=schema)
