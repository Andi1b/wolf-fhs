"""Config flow and polling interval options for WOLF FHS."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from pymodbus.client import AsyncModbusTcpClient

from .const import (
    CONF_SCAN_INTERVAL, CONF_SLAVE, DEFAULT_PORT, DEFAULT_SCAN_INTERVAL,
    DEFAULT_SLAVE, DOMAIN, MIN_SCAN_INTERVAL,
)


class WolfFHSConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            client = AsyncModbusTcpClient(
                host=user_input[CONF_HOST], port=user_input[CONF_PORT], timeout=3
            )
            try:
                await client.connect()
                if not client.connected:
                    errors["base"] = "cannot_connect"
                else:
                    result = await client.read_input_registers(
                        address=119, count=1, device_id=user_input[CONF_SLAVE]
                    )
                    if result.isError() or not getattr(result, "registers", None) or len(result.registers) != 1:
                        errors["base"] = "invalid_slave"
                    else:
                        await self.async_set_unique_id(f'{user_input[CONF_HOST]}_{user_input[CONF_SLAVE]}')
                        self._abort_if_unique_id_configured()
                        return self.async_create_entry(
                            title=f'WOLF FHS ({user_input[CONF_HOST]})', data=user_input
                        )
            except Exception:
                errors["base"] = "cannot_connect"
            finally:
                client.close()

        schema = vol.Schema({
            vol.Required(CONF_HOST, default="192.168.1.48"): str,
            vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            vol.Required(CONF_SLAVE, default=DEFAULT_SLAVE): vol.All(vol.Coerce(int), vol.Range(min=1, max=247)),
            vol.Required(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=600)),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    def async_get_options_flow(config_entry):
        return WolfFHSOptionsFlow(config_entry)


class WolfFHSOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self._config_entry = config_entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        schema = vol.Schema({
            vol.Required(
                CONF_SCAN_INTERVAL,
                default=self._config_entry.options.get(
                    CONF_SCAN_INTERVAL,
                    self._config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ),
            ): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=600))
        })
        return self.async_show_form(step_id="init", data_schema=schema)
