"""DataUpdateCoordinator for PoolComm."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from poolcomm import (
    AuthenticationError,
    PoolCommClient,
    PoolCommError,
    PoolReading,
    PoolUnit,
    SessionExpiredError,
)

from .const import ATTR_READING, ATTR_UNIT, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class PoolCommDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching PoolComm data."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: PoolCommClient,
        unit_id: int,
    ) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=DEFAULT_SCAN_INTERVAL),
        )
        self.client = client
        self.unit_id = unit_id
        self._unit: PoolUnit | None = None

    @property
    def unit(self) -> PoolUnit | None:
        """Return the pool unit."""
        return self._unit

    @property
    def reading(self) -> PoolReading | None:
        """Return the latest reading."""
        if self.data:
            return self.data.get(ATTR_READING)
        return None

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from PoolComm."""
        try:
            # Get unit details (includes thresholds) - less frequently
            if self._unit is None:
                self._unit = await self.client.get_unit_details(self.unit_id)

            # Get latest reading
            reading = await self.client.get_latest_reading(self.unit_id)

            return {
                ATTR_READING: reading,
                ATTR_UNIT: self._unit,
            }

        except AuthenticationError as err:
            # PoolComm rejected the stored credentials: ask the user to sign in again.
            raise ConfigEntryAuthFailed(str(err)) from err

        except SessionExpiredError:
            # Session expired and retry failed; will re-auth on next poll
            _LOGGER.debug("Session expired after retry, will re-authenticate on next poll")
            raise UpdateFailed("Session expired")

        except PoolCommError as err:
            raise UpdateFailed(f"Error communicating with PoolComm: {err}") from err
