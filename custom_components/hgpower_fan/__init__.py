"""HG Power SX100M / SX150M / SX200M integration (native radio_frequency consumer)."""

from __future__ import annotations

import asyncio
from collections.abc import Sequence

from homeassistant.components.radio_frequency import (
    RadioFrequencyCommand,
    async_send_command,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import Context, HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, SHARED_TX_LOCKS_KEY

PLATFORMS: list[Platform] = [Platform.FAN]


def _get_device_lock(hass: HomeAssistant, tx_entity_id: str) -> asyncio.Lock:
    """Return a shared lock per physical RF transceiver so sibling integrations never collide."""
    locks: dict[str, asyncio.Lock] = hass.data.setdefault(SHARED_TX_LOCKS_KEY, {})
    ent_reg = er.async_get(hass)
    entry = ent_reg.async_get(tx_entity_id)
    lock_key = entry.device_id if entry is not None and entry.device_id else tx_entity_id
    lock = locks.get(lock_key)
    if lock is None:
        lock = asyncio.Lock()
        locks[lock_key] = lock
    return lock


async def async_transmit_sequence(
    hass: HomeAssistant,
    tx_entity_id: str,
    steps: Sequence[tuple[RadioFrequencyCommand, float]],
    *,
    context: Context | None = None,
) -> None:
    """Send raw RF bursts sequentially under the shared transceiver lock."""
    lock = _get_device_lock(hass, tx_entity_id)
    async with lock:
        for command, post_gap_s in steps:
            await async_send_command(hass, tx_entity_id, command, context=context)
            air_time = (
                command.air_time_seconds()  # type: ignore[attr-defined]
                if hasattr(command, "air_time_seconds")
                else 0.0
            )
            wait_s = air_time + post_gap_s
            if wait_s > 0:
                await asyncio.sleep(wait_s)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up an HG Power SX100M / SX150M / SX200M fan from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload an HG Power fan config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)
