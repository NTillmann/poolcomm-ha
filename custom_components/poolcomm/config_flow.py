"""Config flow for PoolComm integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME

from poolcomm import AuthenticationError, PoolCommClient, PoolCommError

from .const import CONF_UNIT_ID, DOMAIN

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): str,
    }
)


class PoolCommConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for PoolComm."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize flow."""
        self._username: str | None = None
        self._password: str | None = None
        self._units: list[tuple[int, str]] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._username = user_input[CONF_USERNAME]
            self._password = user_input[CONF_PASSWORD]

            try:
                async with PoolCommClient(self._username, self._password) as client:
                    units = await client.get_units()

                if not units:
                    errors["base"] = "no_units"
                elif len(units) == 1:
                    # Only one unit, use it directly
                    return await self._create_entry(units[0].unit_id, units[0].name)
                else:
                    # Multiple units, let user choose
                    self._units = [(u.unit_id, u.name) for u in units]
                    return await self.async_step_select_unit()

            except AuthenticationError:
                errors["base"] = "invalid_auth"
            except PoolCommError:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )

    async def async_step_select_unit(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle unit selection for accounts with multiple units."""
        if user_input is not None:
            unit_id = user_input[CONF_UNIT_ID]
            unit_dict = dict(self._units)
            unit_name = unit_dict.get(unit_id, f"Pool {unit_id}")
            return await self._create_entry(unit_id, unit_name)

        unit_options = {uid: name for uid, name in self._units}

        return self.async_show_form(
            step_id="select_unit",
            data_schema=vol.Schema(
                {vol.Required(CONF_UNIT_ID): vol.In(unit_options)}
            ),
        )

    async def _create_entry(self, unit_id: int, unit_name: str) -> ConfigFlowResult:
        """Create the config entry."""
        # Check if this unit is already configured
        await self.async_set_unique_id(str(unit_id))
        self._abort_if_unique_id_configured()
        
        return self.async_create_entry(
            title=unit_name,
            data={
                CONF_USERNAME: self._username,
                CONF_PASSWORD: self._password,
                CONF_UNIT_ID: unit_id,
            },
        )
