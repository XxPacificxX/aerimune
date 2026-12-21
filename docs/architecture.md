# Aerimune computer architecture

Aerimune has three tiers: a **room unit** that senses and cleans, a **building hub** that decides and coordinates, and a **dashboard** that shows trends. A **Protect** layer runs through all three.

```mermaid
flowchart LR
  subgraph Room unit
    S[Sensor cartridge] --> MCU[Microcontroller + secure element]
    MCU --> ACT[Fresh-air damper, HEPA fan, UV-C in duct]
  end
  subgraph Building hub
    D[Decision engine] --> R[Response controller]
    L[Trend monitor]
  end
  subgraph Dashboard
    UI[Staff dashboard and alerts]
  end
  MCU -- signed readings --> D
  R -- commands --> MCU
  D --> L --> UI
  P[[Protect: firmware signatures, device allowlist, signed readings]] -.-> MCU
  P -.-> D
```

## Tiers

| Tier | Hardware (proposed) | Job | Code in this repo |
| --- | --- | --- | --- |
| Room unit | Sensor cartridge, low-power microcontroller with a potentiostat front end, secure element chip, relays for fan, damper and UV-C | Take a reading every few seconds, sign it, drive the equipment | `aerimune/sensor.py`, `aerimune/response.py` |
| Building hub | Small single-board computer on the school network | Confirm readings, switch cleaning on and off, watch trends across rooms | `aerimune/decision.py`, `aerimune/learning.py`, `aerimune/system.py` |
| Dashboard | Web page served by the hub | Show each room's state, the event log and early warnings | `site/demo/index.html` (simulated) |
| Protect | Secure element in each unit, signed firmware, network allowlist | Keep devices and data trustworthy | `aerimune/security.py` |

## How a reading flows

1. The sensor turns surface binding into a current in nanoamps. The calibration curve converts it to a 0 to 100 signal index (`Calibration.index_for`).
2. The room unit signs the reading with its own device key (`ReadingSigner`). The hub rejects any reading whose signature fails.
3. The decision engine needs **two readings in a row** over the alert line before acting, so a one-off dust spike is ignored. Cleaning stays on until the signal falls below **half** the line (hysteresis), so equipment does not flicker on and off.
4. The response controller boosts fresh air and turns on HEPA. UV-C turns on **only if the enclosure is closed** (safety interlock).
5. The trend monitor keeps a slow baseline for each room and raises a building-wide early warning when two or more rooms are rising at once.

## Security design (defensive only)

- **Signed firmware:** each unit checks its software signature at every cycle. A failed check isolates that sensor until verified software is restored.
- **Device allowlist:** only registered units may join the network. Unknown devices are blocked and logged.
- **Signed readings:** tampered or replayed data is rejected.
- **Scope:** the system protects only the devices and network its owner controls. It never scans or acts on other systems.

The demo uses HMAC-SHA256 so it runs with no extra libraries. A real unit would use public-key signatures (for example Ed25519) with keys stored in the secure element.

## Real components in this repo

- **Hub server:** `python -m aerimune.hub` runs the building hub over HTTP. It rejects unknown devices, bad signatures and replayed readings, and returns fan, HEPA and UV-C commands.
- **Room-unit firmware:** `firmware/room-unit/room-unit.ino` runs on an ESP32 with a CO2 sensor, signs each reading in the same format the hub checks, and falls back to its own rule if the hub is down.
- **Biosensor models:** `aerimune/biosensor/` covers binding kinetics, calibration fitting, detection limit, drift correction and cartridge health.

## Running the code

```
python -m aerimune          # run a scripted scenario and print the event log
python -m unittest -v       # run the 26 tests
python -m aerimune.hub      # start the hub
```

Requires Python 3.9 or newer. No other dependencies.
