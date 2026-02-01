"""Binary sensor platform for PoolComm."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from poolcomm import PoolReading

from . import PoolCommConfigEntry
from .const import DOMAIN
from .coordinator import PoolCommDataUpdateCoordinator


@dataclass(frozen=True, kw_only=True)
class PoolCommBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes a PoolComm binary sensor entity."""

    value_fn: Callable[[PoolReading], bool]


BINARY_SENSOR_DESCRIPTIONS: tuple[PoolCommBinarySensorEntityDescription, ...] = (
    PoolCommBinarySensorEntityDescription(
        key="ph_tank_low",
        translation_key="ph_tank_low",
        name="pH Tank Low",
        icon="mdi:flask-empty-outline",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.ph_tank_low,
    ),
    PoolCommBinarySensorEntityDescription(
        key="orp_tank_low",
        translation_key="orp_tank_low",
        name="ORP Tank Low",
        icon="mdi:flask-empty-outline",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.orp_tank_low,
    ),
    PoolCommBinarySensorEntityDescription(
        key="ph_overfeed",
        translation_key="ph_overfeed",
        name="pH Overfeed",
        icon="mdi:flask-round-bottom-empty",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.ph_overfeed,
    ),
    PoolCommBinarySensorEntityDescription(
        key="orp_overfeed",
        translation_key="orp_overfeed",
        name="ORP Overfeed",
        icon="mdi:flask-round-bottom-empty",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.orp_overfeed,
    ),
    PoolCommBinarySensorEntityDescription(
        key="no_flow",
        translation_key="no_flow",
        name="No Flow",
        icon="mdi:water-off",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.no_flow,
    ),
    PoolCommBinarySensorEntityDescription(
        key="service_request",
        translation_key="service_request",
        name="Service Request",
        icon="mdi:wrench",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.service_request,
    ),
    PoolCommBinarySensorEntityDescription(
        key="warning",
        translation_key="warning",
        name="Warning",
        icon="mdi:alert",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.has_warning,
    ),
    PoolCommBinarySensorEntityDescription(
        key="any_issue",
        translation_key="any_issue",
        name="Any Issue",
        icon="mdi:alert-circle",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda r: r.has_any_issue,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PoolCommConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up PoolComm binary sensors."""
    coordinator = entry.runtime_data

    entities: list[PoolCommBinarySensor] = [
        PoolCommBinarySensor(coordinator, description)
        for description in BINARY_SENSOR_DESCRIPTIONS
    ]

    async_add_entities(entities)


class PoolCommBinarySensor(
    CoordinatorEntity[PoolCommDataUpdateCoordinator], BinarySensorEntity
):
    """Representation of a PoolComm binary sensor."""

    entity_description: PoolCommBinarySensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PoolCommDataUpdateCoordinator,
        description: PoolCommBinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary sensor."""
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
    def is_on(self) -> bool | None:
        """Return true if the binary sensor is on."""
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

        attrs = {"last_reading": reading.timestamp.isoformat()}

        # Add warning description for warning sensor
        if self.entity_description.key == "warning" and reading.warning:
            attrs["description"] = reading.warning

        return attrs
