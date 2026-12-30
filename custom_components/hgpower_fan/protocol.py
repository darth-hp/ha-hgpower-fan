"""RC-Switch Protocol 1 (ASK/OOK) encoder for HG Power SX100M / SX150M / SX200M fans."""

from __future__ import annotations

from .const import DEFAULT_FAN_PULSE_US, DEFAULT_FAN_REPEATS

try:
    from rf_protocols import ModulationType, RadioFrequencyCommand
except ImportError:  # pragma: no cover - fallback for local unit tests outside HA
    from enum import StrEnum

    class ModulationType(StrEnum):
        OOK = "OOK"

    class RadioFrequencyCommand:
        def __init__(
            self,
            *,
            frequency: int,
            modulation: ModulationType,
            repeat_count: int = 0,
            symbol_rate: int | None = None,
            output_power: float | None = None,
        ) -> None:
            self.frequency = frequency
            self.modulation = modulation
            self.repeat_count = repeat_count
            self.symbol_rate = symbol_rate
            self.output_power = output_power


# 4-bit commands shared by HG Power SX100M / SX150M / SX200M remotes
# (FORWARD = exhaust/OUT, REVERSE = intake/IN)
FAN_CMD_ON_OFF = "0001"
FAN_CMD_SPEED_1 = "0010"
FAN_CMD_REVERSE = "0011"
FAN_CMD_FORWARD = "0100"
FAN_CMD_SPEED_3 = "0101"
FAN_CMD_SPEED_2 = "1000"


def build_rc_switch_proto1_timings(
    code_24bit: str,
    pulse_length: int = DEFAULT_FAN_PULSE_US,
    repeats: int = DEFAULT_FAN_REPEATS,
) -> list[int]:
    """Encode a binary RC-Switch Protocol 1 code into signed microsecond timings."""
    bits = code_24bit.strip()
    if not bits or any(ch not in ("0", "1") for ch in bits):
        raise ValueError(f"Expected binary RC-Switch code, got {code_24bit!r}")
    if pulse_length <= 0:
        raise ValueError("pulse_length must be > 0")
    if repeats < 1:
        raise ValueError("repeats must be >= 1")

    single: list[int] = []
    for ch in bits:
        if ch == "1":
            single.append(3 * pulse_length)
            single.append(-1 * pulse_length)
        else:
            single.append(1 * pulse_length)
            single.append(-3 * pulse_length)
    # Sync pulse [1, 31] (leading + trailing so all repeats are cleanly framed)
    sync = [1 * pulse_length, -31 * pulse_length]
    single.extend(sync)

    return sync + single * repeats


class RcSwitchCommand(RadioFrequencyCommand):
    """Raw timing command for an RC-Switch Protocol 1 transmission."""

    def __init__(
        self,
        *,
        frequency: int,
        code: str,
        pulse_length: int = DEFAULT_FAN_PULSE_US,
        repeats: int = DEFAULT_FAN_REPEATS,
    ) -> None:
        super().__init__(
            frequency=frequency,
            modulation=ModulationType.OOK,
            repeat_count=0,
        )
        self._timings = build_rc_switch_proto1_timings(code, pulse_length, repeats)

    def get_raw_timings(self) -> list[int]:
        return self._timings

    def air_time_seconds(self) -> float:
        return sum(abs(t) for t in self._timings) / 1_000_000.0
