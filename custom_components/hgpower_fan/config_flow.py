"""Config flow for HG Power SX100M / SX150M / SX200M Fan."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_FAN_PREFIX,
    CONF_FREQUENCY_HZ,
    CONF_MODEL,
    CONF_NAME,
    CONF_PULSE_LENGTH,
    CONF_REPEATS,
    CONF_TX_ENTITY,
    DEFAULT_FAN_PREFIX,
    DEFAULT_FAN_PULSE_US,
    DEFAULT_FAN_REPEATS,
    DEFAULT_FREQUENCY_HZ,
    DEFAULT_MODEL,
    DEFAULT_NAME,
    DOMAIN,
    SUPPORTED_MODELS,
)


def _validate_fan_prefix(raw: str) -> str:
    cleaned = raw.strip()
    if not cleaned or any(ch not in ("0", "1") for ch in cleaned):
        raise ValueError("Prefix must contain only 0 and 1")
    return cleaned


class HgPowerSxmConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for HG Power SX100M / SX150M / SX200M Fan."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow handler."""
        return HgPowerSxmOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Configure an HG Power SX100M, SX150M, or SX200M reversible fan."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                prefix = _validate_fan_prefix(user_input[CONF_FAN_PREFIX])
            except ValueError:
                errors[CONF_FAN_PREFIX] = "invalid_fan_prefix"
            else:
                data = {
                    CONF_MODEL: user_input[CONF_MODEL],
                    CONF_NAME: user_input[CONF_NAME].strip(),
                    CONF_TX_ENTITY: user_input[CONF_TX_ENTITY],
                    CONF_FREQUENCY_HZ: int(user_input[CONF_FREQUENCY_HZ]),
                    CONF_FAN_PREFIX: prefix,
                    CONF_PULSE_LENGTH: int(user_input[CONF_PULSE_LENGTH]),
                    CONF_REPEATS: int(user_input[CONF_REPEATS]),
                }
                return self.async_create_entry(title=data[CONF_NAME], data=data)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_MODEL, default=DEFAULT_MODEL): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=list(SUPPORTED_MODELS),
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                    vol.Required(CONF_TX_ENTITY): selector.EntitySelector(
                        selector.EntitySelectorConfig(domain="radio_frequency")
                    ),
                    vol.Required(
                        CONF_FREQUENCY_HZ, default=DEFAULT_FREQUENCY_HZ
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=300_000_000,
                            max=928_000_000,
                            step=1000,
                            unit_of_measurement="Hz",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Required(CONF_FAN_PREFIX, default=DEFAULT_FAN_PREFIX): str,
                    vol.Required(
                        CONF_PULSE_LENGTH, default=DEFAULT_FAN_PULSE_US
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=50,
                            max=2000,
                            step=10,
                            unit_of_measurement="µs",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Required(
                        CONF_REPEATS, default=DEFAULT_FAN_REPEATS
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=1,
                            max=16,
                            step=1,
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                }
            ),
            errors=errors,
        )


class HgPowerSxmOptionsFlow(OptionsFlow):
    """Allow tuning frequency, prefix, and entity bindings without re-adding the fan."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        cfg = {**self.config_entry.data, **self.config_entry.options}

        if user_input is not None:
            try:
                prefix = _validate_fan_prefix(user_input[CONF_FAN_PREFIX])
            except ValueError:
                errors[CONF_FAN_PREFIX] = "invalid_fan_prefix"
            else:
                options = {
                    CONF_MODEL: user_input[CONF_MODEL],
                    CONF_TX_ENTITY: user_input[CONF_TX_ENTITY],
                    CONF_FREQUENCY_HZ: int(user_input[CONF_FREQUENCY_HZ]),
                    CONF_FAN_PREFIX: prefix,
                    CONF_PULSE_LENGTH: int(user_input[CONF_PULSE_LENGTH]),
                    CONF_REPEATS: int(user_input[CONF_REPEATS]),
                }
                return self.async_create_entry(data=options)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_MODEL, default=cfg.get(CONF_MODEL, DEFAULT_MODEL)
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=list(SUPPORTED_MODELS),
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Required(
                        CONF_TX_ENTITY, default=cfg.get(CONF_TX_ENTITY)
                    ): selector.EntitySelector(
                        selector.EntitySelectorConfig(domain="radio_frequency")
                    ),
                    vol.Required(
                        CONF_FREQUENCY_HZ,
                        default=cfg.get(CONF_FREQUENCY_HZ, DEFAULT_FREQUENCY_HZ),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=300_000_000,
                            max=928_000_000,
                            step=1000,
                            unit_of_measurement="Hz",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Required(
                        CONF_FAN_PREFIX,
                        default=cfg.get(CONF_FAN_PREFIX, DEFAULT_FAN_PREFIX),
                    ): str,
                    vol.Required(
                        CONF_PULSE_LENGTH,
                        default=cfg.get(CONF_PULSE_LENGTH, DEFAULT_FAN_PULSE_US),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=50,
                            max=2000,
                            step=10,
                            unit_of_measurement="µs",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Required(
                        CONF_REPEATS,
                        default=cfg.get(CONF_REPEATS, DEFAULT_FAN_REPEATS),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=1,
                            max=16,
                            step=1,
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                }
            ),
            errors=errors,
        )
