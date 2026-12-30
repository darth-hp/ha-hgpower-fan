"""Constants for the HG Power SX100M / SX150M / SX200M Fan integration."""

from __future__ import annotations

DOMAIN = "hgpower_fan"
SHARED_TX_LOCKS_KEY = "radio_frequency_tx_locks"

CONF_MODEL = "model"
CONF_NAME = "name"
CONF_TX_ENTITY = "tx_entity"
CONF_FREQUENCY_HZ = "frequency_hz"
CONF_FAN_PREFIX = "fan_prefix"
CONF_PULSE_LENGTH = "pulse_length"
CONF_REPEATS = "repeats"

SUPPORTED_MODELS: tuple[str, ...] = ("SX100M", "SX150M", "SX200M")
DEFAULT_MODEL = "SX150M"
DEFAULT_NAME = "HG Power Fan"
DEFAULT_FREQUENCY_HZ = 433_920_000
DEFAULT_FAN_PREFIX = ""
DEFAULT_FAN_PULSE_US = 300
DEFAULT_FAN_REPEATS = 4
