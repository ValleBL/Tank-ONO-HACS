"""Data update coordinator for Tank ONO."""
from __future__ import annotations

from datetime import timedelta

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)
from homeassistant.util import dt as dt_util

from .const import SOURCE_URL
from .parser import TankOnoParseError, parse_prices


class TankOnoCoordinator(DataUpdateCoordinator[dict[str, dict[str, float]]]):
    """Fetch all prices once and share them with the sensor entities."""

    def __init__(
        self, hass: HomeAssistant, selected_fuels: list[str], scan_interval: int
    ) -> None:
        self.selected_fuels = tuple(selected_fuels)
        self.last_successful_update = None
        self.session = async_get_clientsession(hass)
        super().__init__(
            hass,
            logger=__import__("logging").getLogger(__name__),
            name="Tank ONO",
            update_interval=timedelta(seconds=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, dict[str, float]]:
        """Retrieve and parse the ONO price list."""
        try:
            async with self.session.get(
                SOURCE_URL,
                timeout=aiohttp.ClientTimeout(total=20),
                headers={"User-Agent": "HomeAssistant-TankONO/1.0"},
            ) as response:
                response.raise_for_status()
                html = await response.text()
            prices = parse_prices(html)

            missing = set(self.selected_fuels) - prices.keys()
            if missing:
                raise TankOnoParseError(
                    "The ONO page did not contain selected products: "
                    + ", ".join(sorted(missing))
                )
        except (aiohttp.ClientError, TimeoutError, TankOnoParseError) as err:
            raise UpdateFailed(f"Unable to update Tank ONO prices: {err}") from err

        self.last_successful_update = dt_util.utcnow()
        return prices
