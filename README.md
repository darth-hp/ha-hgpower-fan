# HG Power SX100M / SX150M / SX200M Fan for Home Assistant

[![Validate](https://img.shields.io/github/actions/workflow/status/darth-hp/ha-hgpower-fan/validate.yml?branch=main&label=Validate)](https://github.com/darth-hp/ha-hgpower-fan/actions/workflows/validate.yml)
[![Home Assistant Marketplace](https://img.shields.io/badge/HA%20Marketplace-Custom-41BDF5.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=darth-hp&repository=ha-hgpower-fan&category=integration)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=darth-hp&repository=ha-hgpower-fan&category=integration)

Control **HG Power** reversible 433 MHz **ASK/OOK** exhaust/intake fans in Home Assistant through any compatible `radio_frequency` transmitter entity.

## Supported Models

The wireless 433 MHz remote control protocol (RC-Switch Protocol 1) is identical across the series — only duct diameter and airflow capacity differ:

| Model | Duct Diameter | RF Protocol |
| :--- | :--- | :--- |
| **HG Power SX100M** | 100 mm | 433 MHz ASK/OOK (RC-Switch Protocol 1) |
| **HG Power SX150M** | 150 mm | 433 MHz ASK/OOK (RC-Switch Protocol 1) |
| **HG Power SX200M** | 200 mm | 433 MHz ASK/OOK (RC-Switch Protocol 1) |

## Features

* **3 speed levels** (`33%` / `66%` / `100%`).
* **Bidirectional airflow:** switch between **Exhaust / OUT** (`forward`) and **Intake / IN** (`reverse`).
* **Idempotent `turn_off`:** because the original remote only exposes an `ON/OFF` toggle, turning off sends `Speed 1` → `600 ms` → `ON/OFF` so the fan reliably ends up off regardless of its prior state.
* **Clean RC-Switch Protocol 1 framing:** includes both leading and trailing `[1, 31]` sync pulses so every repeat frame is cleanly framed.
* **Per-device TX crystal offset calibration:** adjust the exact TX frequency in Hz directly from the integration's **Configure** dialog.
* **Cross-integration TX lock:** synchronizes transmissions per physical transceiver via `hass.data["radio_frequency_tx_locks"]`, so sibling integrations sharing the same RF bridge never collide.

> **Direction reversal pause:** When switching between Exhaust and Intake while running, the fan motor automatically stops and pauses for **~8 seconds** before spinning up in the opposite direction.

## Prerequisites

Because these fans use plain **433 MHz ASK/OOK**, this integration works with **any** Home Assistant `radio_frequency` OOK transmitter entity.

* **Recommended hardware bridge:** [`darth-hp/esphome-cc1101-rf-proxy`](https://github.com/darth-hp/esphome-cc1101-rf-proxy) (ESP32 + CC1101, silent `IDLE` by default, exposes `CC1101 OOK TX`).

## Installation

### Via Home Assistant Marketplace (recommended)

1. Click the **Open in Marketplace** badge above, or go to **Settings → Marketplace → ⋮ → Custom repositories**, add `https://github.com/darth-hp/ha-hgpower-fan` as **Integration**, and install **HG Power SX100M / SX150M / SX200M Fan**.
2. Restart Home Assistant.

*(Manual install: copy `custom_components/hgpower_fan/` into `/config/custom_components/hgpower_fan/` and restart Home Assistant.)*

## Configuration

Go to **Settings → Devices & Services → Add Integration → HG Power SX100M / SX150M / SX200M Fan**:

1. Choose your **Model** (`SX100M`, `SX150M`, or `SX200M`).
2. Enter a **Name** for the fan.
3. Select your **ASK/OOK transmitter** entity (e.g. `CC1101 OOK TX`).
4. Enter the **TX frequency in Hz** (default `433920000`; adjust to compensate crystal offset if needed).
5. Enter your remote's **20-bit binary prefix** (the fixed first 20 bits of the 24-bit RC-Switch code).
6. Adjust **Base pulse length** (default `300` µs) and **Repeats** (default `4`) if needed.

### Command Reference (4-bit Suffixes)

| Command | 4-bit Suffix |
| :--- | :--- |
| ON / OFF (toggle) | `0001` |
| Speed 1 (Low) | `0010` |
| Reverse / Intake (`IN`) | `0011` |
| Forward / Exhaust (`OUT`) | `0100` |
| Speed 3 (High) | `0101` |
| Speed 2 (Medium) | `1000` |

## Running Tests

The protocol unit tests are self-contained and require no Home Assistant installation:

```bash
python3 -m unittest discover -s tests -v
```

## License

Licensed under the [Apache License 2.0](LICENSE).
