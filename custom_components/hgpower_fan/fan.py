"""Fan platform for HG Power SX100M / SX150M / SX200M reversible 433 MHz fans."""

from __future__ import annotations

import math
from typing import Any, override

from homeassistant.components.fan import (
    DIRECTION_FORWARD,
    DIRECTION_REVERSE,
    FanEntity,
    FanEntityFeature,
)
from homeassistant.components.radio_frequency import (
    RadioFrequencyTransmitterConsumerEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util.percentage import (
    percentage_to_ranged_value,
    ranged_value_to_percentage,
)

from . import async_transmit_sequence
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
)
from .protocol import (
    FAN_CMD_FORWARD,
    FAN_CMD_ON_OFF,
    FAN_CMD_REVERSE,
    FAN_CMD_SPEED_1,
    FAN_CMD_SPEED_2,
    FAN_CMD_SPEED_3,
    RcSwitchCommand,
)

_SPEED_RANGE = (1, 3)
_SPEED_CODES = {
    1: FAN_CMD_SPEED_1,
    2: FAN_CMD_SPEED_2,
    3: FAN_CMD_SPEED_3,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up HG Power SX100M / SX150M / SX200M fan entity."""
    async_add_entities([HgPowerSxmFan(entry)])


class HgPowerSxmFan(
    RadioFrequencyTransmitterConsumerEntity, RestoreEntity, FanEntity
):
    """HG Power SX100M / SX150M / SX200M reversible fan over radio_frequency OOK."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_speed_count = 3
    _attr_assumed_state = True
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.DIRECTION
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    def __init__(self, entry: ConfigEntry) -> None:
        cfg = {**entry.data, **entry.options}
        self._rf_transmitter_entity_id = cfg[CONF_TX_ENTITY]
        self._frequency_hz = int(cfg.get(CONF_FREQUENCY_HZ, DEFAULT_FREQUENCY_HZ))
        self._prefix = str(cfg.get(CONF_FAN_PREFIX, DEFAULT_FAN_PREFIX)).strip()
        self._pulse_length = int(cfg.get(CONF_PULSE_LENGTH, DEFAULT_FAN_PULSE_US))
        self._repeats = int(cfg.get(CONF_REPEATS, DEFAULT_FAN_REPEATS))
        self._model = str(cfg.get(CONF_MODEL, DEFAULT_MODEL))

        self._speed = 1
        self._attr_is_on = False
        self._attr_current_direction = DIRECTION_FORWARD
        self._attr_unique_id = f"{entry.entry_id}_fan"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=cfg.get(CONF_NAME, DEFAULT_NAME),
            manufacturer="HG Power",
            model=self._model,
        )

    @property
    @override
    def is_on(self) -> bool:
        return bool(self._attr_is_on)

    @property
    @override
    def percentage(self) -> int | None:
        if not self._attr_is_on:
            return 0
        return ranged_value_to_percentage(_SPEED_RANGE, self._speed)

    def _build_cmd(self, suffix: str) -> RcSwitchCommand:
        return RcSwitchCommand(
            frequency=self._frequency_hz,
            code=f"{self._prefix}{suffix}",
            pulse_length=self._pulse_length,
            repeats=self._repeats,
        )

    @override
    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None:
            self._attr_is_on = last_state.state == STATE_ON
            pct = last_state.attributes.get("percentage")
            if isinstance(pct, (int, float)) and pct > 0:
                self._speed = max(
                    1, min(3, math.ceil(percentage_to_ranged_value(_SPEED_RANGE, pct)))
                )
            direction = last_state.attributes.get("direction")
            if direction in (DIRECTION_FORWARD, DIRECTION_REVERSE):
                self._attr_current_direction = direction

    @override
    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        if percentage is not None:
            if percentage <= 0:
                await self.async_turn_off()
                return
            self._speed = max(
                1,
                min(3, math.ceil(percentage_to_ranged_value(_SPEED_RANGE, percentage))),
            )

        await async_transmit_sequence(
            self.hass,
            self._rf_transmitter_entity_id,
            [(self._build_cmd(_SPEED_CODES[self._speed]), 0.050)],
            context=self._context,
        )
        self._attr_is_on = True
        self.async_write_ha_state()

    @override
    async def async_set_percentage(self, percentage: int) -> None:
        if percentage <= 0:
            await self.async_turn_off()
            return
        await self.async_turn_on(percentage=percentage)

    @override
    async def async_set_direction(self, direction: str) -> None:
        suffix = FAN_CMD_REVERSE if direction == DIRECTION_REVERSE else FAN_CMD_FORWARD
        await async_transmit_sequence(
            self.hass,
            self._rf_transmitter_entity_id,
            [(self._build_cmd(suffix), 0.050)],
            context=self._context,
        )
        self._attr_current_direction = direction
        self.async_write_ha_state()

    @override
    async def async_turn_off(self, **kwargs: Any) -> None:
        # Idempotent off sequence: force Speed 1 (turns fan on if off), wait 600 ms, then toggle ON/OFF
        await async_transmit_sequence(
            self.hass,
            self._rf_transmitter_entity_id,
            [
                (self._build_cmd(FAN_CMD_SPEED_1), 0.600),
                (self._build_cmd(FAN_CMD_ON_OFF), 0.050),
            ],
            context=self._context,
        )
        self._attr_is_on = False
        self.async_write_ha_state()
