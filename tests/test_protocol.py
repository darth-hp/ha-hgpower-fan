"""Self-contained unit tests for the HG Power SX100M/SX150M/SX200M RC-Switch encoder."""

from __future__ import annotations

from pathlib import Path
import sys
import types
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
COMP_DIR = REPO_ROOT / "custom_components"

# Register minimal package stub so protocol module imports cleanly without HA installed
sys.path.insert(0, str(COMP_DIR))
pkg = types.ModuleType("hgpower_fan")
pkg.__path__ = [str(COMP_DIR / "hgpower_fan")]
sys.modules.setdefault("hgpower_fan", pkg)

from hgpower_fan.protocol import (  # noqa: E402
    FAN_CMD_FORWARD,
    FAN_CMD_ON_OFF,
    FAN_CMD_REVERSE,
    FAN_CMD_SPEED_1,
    FAN_CMD_SPEED_2,
    FAN_CMD_SPEED_3,
    RcSwitchCommand,
    build_rc_switch_proto1_timings,
)

# Synthetic 20-bit prefix for unit testing
TEST_FAN_PREFIX = "10101010110011001010"


class TestRcSwitchProtocol(unittest.TestCase):
    def test_proto1_encoding(self) -> None:
        timings = build_rc_switch_proto1_timings(
            f"{TEST_FAN_PREFIX}{FAN_CMD_SPEED_1}", 300, 4
        )
        # Leading sync (2 entries) + each repeat: 24 bits * 2 entries + 2 sync entries = 50 entries
        self.assertEqual(len(timings), 2 + 4 * 50)
        self.assertEqual(timings[:2], [300, -31 * 300])
        self.assertEqual(timings[50:52], [300, -31 * 300])
        self.assertEqual(timings[-2:], [300, -31 * 300])

        cmd = RcSwitchCommand(
            frequency=433_920_000,
            code=f"{TEST_FAN_PREFIX}{FAN_CMD_ON_OFF}",
            pulse_length=300,
            repeats=4,
        )
        # Leading sync (32 T) + 4 * (24*4 + 32) T = 544 T
        self.assertAlmostEqual(
            cmd.air_time_seconds(), (32 + 4 * 128) * 300 / 1_000_000.0, places=6
        )

        for suffix in (
            FAN_CMD_ON_OFF,
            FAN_CMD_SPEED_1,
            FAN_CMD_SPEED_2,
            FAN_CMD_SPEED_3,
            FAN_CMD_FORWARD,
            FAN_CMD_REVERSE,
        ):
            encoded = build_rc_switch_proto1_timings(f"{TEST_FAN_PREFIX}{suffix}", 300, 1)
            self.assertEqual(len(encoded), 2 + 50)

        with self.assertRaises(ValueError):
            build_rc_switch_proto1_timings("1021", 300, 1)
        with self.assertRaises(ValueError):
            build_rc_switch_proto1_timings(f"{TEST_FAN_PREFIX}{FAN_CMD_ON_OFF}", 0, 1)
        with self.assertRaises(ValueError):
            build_rc_switch_proto1_timings(f"{TEST_FAN_PREFIX}{FAN_CMD_ON_OFF}", 300, 0)


if __name__ == "__main__":
    unittest.main()
