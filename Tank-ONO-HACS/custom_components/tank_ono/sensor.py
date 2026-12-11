"""Sensors for Tank ONO fuel prices."""
from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
)
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_FUELS, DOMAIN, FUEL_TYPES, SOURCE_URL
from .coordinator import TankOnoCoordinator


@dataclass(frozen=True, kw_only=True)
class TankOnoSensorDescription(SensorEntityDescription):
    """Describe a Tank ONO price sensor."""

    fuel_id: str
    currency: str


def _descriptions() -> tuple[TankOnoSensorDescription, ...]:
    return tuple(
        TankOnoSensorDescription(
            key=f"{fuel_id}_{currency}",
            translation_key=f"{fuel_id}_{currency}",
            name=f"{fuel['label']} ({currency.upper()})",
            fuel_id=fuel_id,
            currency=currency,
            native_unit_of_measurement=currency.upper(),
            suggested_display_precision=3,
            state_class=SensorStateClass.MEASUREMENT,
        )
        for fuel_id, fuel in FUEL_TYPES.items()
        for currency in ("czk", "eur")
    )


SENSOR_DESCRIPTIONS = _descriptions()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up selected price sensors."""
    coordinator: TankOnoCoordinator = hass.data[DOMAIN][entry.entry_id]
    selected = entry.options.get(CONF_FUELS, list(FUEL_TYPES))
    async_add_entities(
        TankOnoPriceSensor(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
        if description.fuel_id in selected
    )


class TankOnoPriceSensor(
    CoordinatorEntity[TankOnoCoordinator], SensorEntity
):
    """Represent one ONO product price in one currency."""

    entity_description: TankOnoSensorDescription

    def __init__(
        self,
        coordinator: TankOnoCoordinator,
        entry: ConfigEntry,
        description: TankOnoSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_has_entity_name = True
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Tank ONO",
            manufacturer="Tank ONO",
            configuration_url=SOURCE_URL,
        )

    @property
    def native_value(self) -> float | None:
        """Return the current price."""
        product = self.coordinator.data.get(self.entity_description.fuel_id)
        if product is None:
            return None
        return product.get(self.entity_description.currency)

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Expose source and last successful update."""
        updated = self.coordinator.last_successful_update
        return {
            "source": SOURCE_URL,
            "last_updated": updated.isoformat() if updated else None,
        }
