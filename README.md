# Aerimune

![Aerimune](brand/wordmark.svg)

A concept for a room-level air protection system that works like a living organism. It **senses** the air, **decides** when a reading is real, **responds** with proven air cleaning, and **learns** from building-wide trends. A security layer **protects** the device and its network.

*Aerimune* combines "aero" (air) and "immune": an immune system for a room.


This is a student research concept and a simulated demo, prepared as a pitch to a school or professor. It is not a medical device and makes no medical claims.

## What's here

| Path | What it is |
| --- | --- |
| [`demo/index.html`](demo/index.html) | Interactive simulated dashboard: four rooms, alerts, air cleaning, trend chart, security panel |
| [`docs/concept-brief.md`](docs/concept-brief.md) | The product idea, first target, how it works, and existing work |
| [`docs/safety-and-ethics.md`](docs/safety-and-ethics.md) | What the project will and will not do, and which reviews would apply later |
| [`docs/architecture.md`](docs/architecture.md) | Computer architecture: room unit, building hub, dashboard, security layer |
| [`docs/biosensor-design.md`](docs/biosensor-design.md) | Concept-level design of the sensor cartridge |
| [`aerimune/`](aerimune) | Python simulation of the whole system (no dependencies) |
| [`aerimune/biosensor/`](aerimune/biosensor) | Biosensor science models: binding, calibration fitting, detection limit, drift, cartridge health |
| [`aerimune/hub.py`](aerimune/hub.py) | Building hub server that accepts only signed readings |
| [`firmware/room-unit/`](firmware/room-unit) | ESP32 firmware and parts list for a safe CO2 and fan prototype |
| [`docs/bench-demo-glucose.md`](docs/bench-demo-glucose.md) | Safe classroom demo of the sensing principle with glucose test strips |
| [`tests/`](tests) | 26 unit tests |
| [`site/index.html`](site/index.html) | One-page project website for professors |
| [`brand/`](brand) | Logo, wordmark and brand guide |
| [`report/Aerimune-report.pdf`](report/Aerimune-report.pdf) | Project report for professors |

## Run the demo

No install needed. Download or clone the repo and open `demo/index.html` in any modern browser.

In the demo:

1. Pick a room and press **Start outbreak**: the signal rises, is confirmed by two readings in a row, and the room turns on fresh air, UV-C and HEPA.
2. Press **Dust spike**: a one-off reading is ignored, showing how false alarms are avoided.
3. Press **Tampered sensor software**: the sensor is isolated until verified software is restored.

All data in the demo is simulated.

## Run the simulation

```
python -m aerimune       # scripted scenario: outbreak, dust spike, rogue device, tampered firmware
python -m unittest -v    # run the tests
python -m aerimune.hub   # start the building hub on 127.0.0.1:8080
python -m aerimune.biosensor 0:20 50:55 100:98 200:190 400:350   # fit a calibration curve
```

Python 3.9 or newer, nothing to install.

## How it works

```
Sense  ->  Decide  ->  Respond  ->  Learn
  ^                                   |
  +------ trends tune thresholds -----+
[ Protect: defensive security around the whole system ]
```

## Safety boundaries

- Design, writing and simulation only. No live viruses, no engineered organisms.
- Any lab testing would happen only in a licensed partner lab, under its biosafety committee.
- The security layer is defensive and protects only systems the owner controls.

See [`docs/safety-and-ethics.md`](docs/safety-and-ethics.md) for the full summary.

## Roadmap

- [x] Concept brief
- [x] Safety and ethics summary
- [x] Simulated dashboard demo
- [x] System software and computer architecture
- [x] Biosensor concept design
- [x] PDF report
- [x] Branding and website
- [x] Biosensor science models, hub server and room-unit firmware
- [x] Safe classroom bench demo
- [ ] Pitch deck for a professor
- [ ] Real CO2 ventilation monitor as a hands-on prototype (optional)
