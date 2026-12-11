"""Config flow for Tank ONO."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_CURRENCIES, CONF_FUELS, CONF_SCAN_INTERVAL, CURRENCIES,
    DEFAULT_CURRENCIES, DEFAULT_FUELS, DEFAULT_SCAN_INTERVAL,
    DOMAIN, FUEL_TYPES, SCAN_INTERVAL_STEP,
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


def _currency_selector() -> selector.SelectSelector:
    """Create the multi-select selector for the price currencies."""
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=[
                selector.SelectOptionDict(value=currency, label=currency.upper())
                for currency in CURRENCIES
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


def _schema(
    fuels: list[str], currencies: list[str], scan_interval_seconds: int
) -> vol.Schema:
    """Build the shared setup/options schema; store the interval in seconds."""
    default_hours = scan_interval_seconds // SCAN_INTERVAL_STEP
    return vol.Schema({
        vol.Required(CONF_FUELS, default=fuels): _fuel_selector(),
        vol.Required(CONF_CURRENCIES, default=currencies): _currency_selector(),
        vol.Required(CONF_SCAN_INTERVAL, default=default_hours): vol.All(
            _scan_interval_selector(),
            vol.Coerce(int),
            vol.Range(min=1, max=24),
        ),
    })


def _validate(user_input: dict[str, Any]) -> str | None:
    """Return an error key for invalid input, or None if it is valid."""
    if not user_input[CONF_FUELS]:
        return "no_fuels"
    if not user_input[CONF_CURRENCIES]:
        return "no_currencies"
    if not 1 <= user_input[CONF_SCAN_INTERVAL] <= 24:
        return "invalid_interval"
    return None


def _to_options(user_input: dict[str, Any]) -> dict[str, Any]:
    """Convert form input (interval in hours) to stored options (seconds)."""
    return {
        **user_input,
        CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL] * SCAN_INTERVAL_STEP,
    }


class TankOnoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Tank ONO."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Configure products, currencies and the polling interval."""
        schema = _schema(
            list(DEFAULT_FUELS), list(DEFAULT_CURRENCIES), DEFAULT_SCAN_INTERVAL
        )
        if user_input is not None:
            if error := _validate(user_input):
                return self.async_show_form(
                    step_id="user", data_schema=schema, errors={"base": error}
                )
            return self.async_create_entry(
                title="Tank ONO", data={}, options=_to_options(user_input)
            )

        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return TankOnoOptionsFlow()


class TankOnoOptionsFlow(OptionsFlow):
    """Allow users to change products, currencies and polling interval."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Manage selected products, currencies and polling interval."""
        options = self.config_entry.options
        schema = _schema(
            options.get(CONF_FUELS, list(DEFAULT_FUELS)),
            options.get(CONF_CURRENCIES, list(DEFAULT_CURRENCIES)),
            options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        if user_input is not None:
            if error := _validate(user_input):
                return self.async_show_form(
                    step_id="init", data_schema=schema, errors={"base": error}
                )
            return self.async_create_entry(title="", data=_to_options(user_input))
        return self.async_show_form(step_id="init", data_schema=schema)
