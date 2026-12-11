"""Config flow for Tank ONO."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_FUELS, CONF_SCAN_INTERVAL, DEFAULT_FUELS, DEFAULT_SCAN_INTERVAL,
    DOMAIN, FUEL_TYPES, MAX_SCAN_INTERVAL, MIN_SCAN_INTERVAL, SCAN_INTERVAL_STEP,
)


def _fuel_selector() -> selector.SelectSelector:
    """Create the multi-select selector used by setup and options."""
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=[
                selector.SelectOptionDict(value=fuel_id, label=data["label"])
                for fuel_id, data in FUEL_TYPES.items()
            ],
            multiple=True,
            mode=selector.SelectSelectorMode.LIST,
        )
    )


def _scan_interval_selector() -> selector.NumberSelector:
    """Create a polling interval selector in whole hours (1 to 24)."""
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=1,
            max=24,
            step=1,
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _schema(fuels: list[str], scan_interval_seconds: int) -> vol.Schema:
    """Build the shared setup/options schema; store the interval in seconds."""
    default_hours = scan_interval_seconds // SCAN_INTERVAL_STEP
    return vol.Schema({
        vol.Required(CONF_FUELS, default=fuels): _fuel_selector(),
        vol.Required(CONF_SCAN_INTERVAL, default=default_hours): vol.All(
            _scan_interval_selector(),
            vol.Coerce(int),
            vol.Range(min=1, max=24),
        ),
    })


class TankOnoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Tank ONO."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Configure products and the polling interval."""
        if user_input is not None:
            if not user_input[CONF_FUELS]:
                return self.async_show_form(
                    step_id="user",
                    data_schema=_schema(list(DEFAULT_FUELS), DEFAULT_SCAN_INTERVAL),
                    errors={"base": "no_fuels"},
                )
            hours = user_input[CONF_SCAN_INTERVAL]
            if not 1 <= hours <= 24:
                return self.async_show_form(
                    step_id="user",
                    data_schema=_schema(list(DEFAULT_FUELS), DEFAULT_SCAN_INTERVAL),
                    errors={"base": "invalid_interval"},
                )
            options = {**user_input, CONF_SCAN_INTERVAL: hours * SCAN_INTERVAL_STEP}
            return self.async_create_entry(title="Tank ONO", data={}, options=options)

        return self.async_show_form(
            step_id="user",
            data_schema=_schema(list(DEFAULT_FUELS), DEFAULT_SCAN_INTERVAL),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return TankOnoOptionsFlow()


class TankOnoOptionsFlow(OptionsFlow):
    """Allow users to change imported products and polling interval."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Manage selected products and polling interval."""
        current_fuels = self.config_entry.options.get(CONF_FUELS, list(DEFAULT_FUELS))
        current_interval = self.config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        if user_input is not None:
            if not user_input[CONF_FUELS]:
                return self.async_show_form(
                    step_id="init", data_schema=_schema(current_fuels, current_interval),
                    errors={"base": "no_fuels"},
                )
            hours = user_input[CONF_SCAN_INTERVAL]
            if not 1 <= hours <= 24:
                return self.async_show_form(
                    step_id="init", data_schema=_schema(current_fuels, current_interval),
                    errors={"base": "invalid_interval"},
                )
            options = {**user_input, CONF_SCAN_INTERVAL: hours * SCAN_INTERVAL_STEP}
            return self.async_create_entry(title="", data=options)
        return self.async_show_form(
            step_id="init", data_schema=_schema(current_fuels, current_interval)
        )
