# Aerimune

A concept for a room-level air protection system that works like a living organism. It **senses** the air, **decides** when a reading is real, **responds** with proven air cleaning, and **learns** from building-wide trends. A security layer **protects** the device and its network.

*Aerimune* combines "aero" (air) and "immune": an immune system for a room.


This is a student research concept and a simulated demo, prepared as a pitch to a school or professor. It is not a medical device and makes no medical claims.

## What's here

| Path | What it is |
| --- | --- |
| [`demo/index.html`](demo/index.html) | Interactive simulated dashboard: four rooms, alerts, air cleaning, trend chart, security panel |
| [`docs/concept-brief.md`](docs/concept-brief.md) | The product idea, first target, how it works, and existing work |
| [`docs/safety-and-ethics.md`](docs/safety-and-ethics.md) | What the project will and will not do, and which reviews would apply later |

## Run the demo

No install needed. Download or clone the repo and open `demo/index.html` in any modern browser.

In the demo:

1. Pick a room and press **Start outbreak**: the signal rises, is confirmed by two readings in a row, and the room turns on fresh air, UV-C and HEPA.
2. Press **Dust spike**: a one-off reading is ignored, showing how false alarms are avoided.
3. Press **Tampered sensor software**: the sensor is isolated until verified software is restored.

All data in the demo is simulated.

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
- [ ] Pitch deck for a professor
- [ ] Real CO2 ventilation monitor as a hands-on prototype (optional)
