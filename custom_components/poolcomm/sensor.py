"""Sensor platform for PoolComm."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfElectricPotential
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from poolcomm import PoolReading

from . import PoolCommConfigEntry
from .const import DOMAIN
from .coordinator import PoolCommDataUpdateCoordinator


@dataclass(frozen=True, kw_only=True)
class PoolCommSensorEntityDescription(SensorEntityDescription):
    """Describes a PoolComm sensor entity."""

    value_fn: Callable[[PoolReading], Any]


SENSOR_DESCRIPTIONS: tuple[PoolCommSensorEntityDescription, ...] = (
    PoolCommSensorEntityDescription(
        key="ph",
        translation_key="ph",
        name="pH",
        icon="mdi:ph",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda r: r.ph,
    ),
    PoolCommSensorEntityDescription(
        key="orp",
        translation_key="orp",
        name="ORP",
        icon="mdi:flash",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.MILLIVOLT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda r: r.orp,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoolCommConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up PoolComm sensors."""
    coordinator = entry.runtime_data

    entities: list[PoolCommSensor] = [
        PoolCommSensor(coordinator, description)
        for description in SENSOR_DESCRIPTIONS
    ]

    async_add_entities(entities)


class PoolCommSensor(CoordinatorEntity[PoolCommDataUpdateCoordinator], SensorEntity):
    """Representation of a PoolComm sensor."""

    entity_description: PoolCommSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PoolCommDataUpdateCoordinator,
        description: PoolCommSensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.unit_id}_{description.key}"

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info."""
        unit = self.coordinator.unit
        return DeviceInfo(
            identifiers={(DOMAIN, str(self.coordinator.unit_id))},
            name=unit.name if unit else f"Pool {self.coordinator.unit_id}",
            manufacturer="Hayward",
            model=f"{unit.unit_type.value} v{unit.version}" if unit else "PoolController",
            serial_number=unit.serial if unit else None,
        )

    @property
    def native_value(self) -> Any:
        """Return the sensor value."""
        reading = self.coordinator.reading
        if reading is None:
            return None
        return self.entity_description.value_fn(reading)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional state attributes."""
        reading = self.coordinator.reading
        if reading is None:
            return {}

        return {
            "last_reading": reading.timestamp.isoformat(),
        }
