# Aerimune biosensor design (concept level)

This is a design concept for discussion with a professor. It contains no lab procedures. Any building or testing of a sensor would be done by a licensed partner lab under its own biosafety approvals.

## What the sensor must do

Notice viral material in a room's air within minutes, report a number the software can trust, and never put anyone at risk.

## Why it is called "living"

Version 1 contains **no living cells and no engineered organisms**. It is "living" in how it behaves: it senses, reacts, recovers and adapts, like an immune system. That choice keeps the device safe to place in classrooms and removes the need for organism-level biosafety review.

## Parts of the cartridge

| Part | What it does | Proposed approach |
| --- | --- | --- |
| Air intake | Pulls room air through the unit and concentrates particles | A quiet fan and particle collector, similar to published air samplers |
| Recognition surface | Binds a specific virus marker and nothing else | Antibody fragments (such as nanobodies) or aptamers, bought ready-made from licensed suppliers |
| Transducer | Turns binding into an electrical signal | Electrochemical electrode read by a potentiostat chip, giving a current in nanoamps |
| Electronics | Reads, calibrates and signs each measurement | Microcontroller plus secure element (see `docs/architecture.md`) |
| Housing | Keeps everything sealed | Disposable, sealed cartridge swapped on a schedule and disposed of under facility rules |

The [WashU real-time air monitor](https://time.com/6294198/covid-19-air-detector/) used this same pattern (air collector, nanobody recognition, electrochemical readout) and reported results in about 5 minutes.

## Future research directions (version 2 and later)

- **Multi-target cartridges:** several recognition spots on one electrode for flu, COVID-19 and RSV at once, as the [BRAVE project](https://source.washu.edu/2025/10/disrupting-infectious-diseasesas/) aims to do for about 25 airborne threats.
- **Cell-free biosensors:** reactions that use biological parts without any living cells. Any such work would need review by a university Institutional Biosafety Committee.
- **Self-checking:** a built-in reference spot so the unit can tell when the cartridge is wearing out.

## How performance would be judged

| Measure | Why it matters | Target to propose |
| --- | --- | --- |
| Time to result | Early action stops spread | Under 10 minutes |
| False alarm rate | Trust; avoids needless panic | Fewer than 1 a month per room |
| Missed detection rate | Safety | Set with the partner lab |
| Cartridge life and cost | Affordable for schools | Set after supplier quotes |

All testing would be done by the partner lab with commercial non-infectious control materials. No testing with live viruses or on people is part of this project.

## Open questions for a professor

- Which recognition chemistry is most stable for weeks at room temperature?
- How much air must be sampled to reach a useful detection limit in a classroom?
- Would the university's lab be willing to evaluate a prototype cartridge?
