"""The PoolComm integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant

from poolcomm import PoolCommClient

from .const import CONF_UNIT_ID, DOMAIN
from .coordinator import PoolCommDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR]

type PoolCommConfigEntry = ConfigEntry[PoolCommDataUpdateCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: PoolCommConfigEntry) -> bool:
    """Set up PoolComm from a config entry."""
    client = PoolCommClient(
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
    )

    coordinator = PoolCommDataUpdateCoordinator(
        hass,
        client,
        entry.data[CONF_UNIT_ID],
    )

    try:
        # Fetch initial data (this will auto-login)
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        # Clean up session on failure
        await client.close()
        raise

    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: PoolCommConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        # Close the client session
        coordinator = entry.runtime_data
        await coordinator.client.close()

    return unload_ok
