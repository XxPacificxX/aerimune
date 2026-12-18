# Safety and ethics summary

The editable version lives in Claude Docs: https://claude.ai/artifact/QENJD4jzayLttWbvdj6PFe

This is a design and research proposal only. Design, writing and simulation are done by the student; any work with biological samples happens only in a licensed lab under its own safety approvals.

## Scope

| The project will | The project will not |
| --- | --- |
| Design the system and write the proposal | Grow, collect or handle live viruses |
| Simulate sensor readings and alerts in software | Create or modify living organisms |
| Review published research and existing products | Claim to diagnose or treat any illness |
| Propose bench tests a licensed partner lab would run with harmless stand-ins | Test on people or collect personal health data |
| Build defensive security for the device it owns | Scan, attack or remove software on anyone else's systems |

## Rules and reviews (only if the idea moves into a lab or toward a product)

| Area | Rule | Who reviews |
| --- | --- | --- |
| Lab biosafety | [NIH Guidelines](https://osp.od.nih.gov/wp-content/uploads/NIH_Guidelines.pdf) | University [Institutional Biosafety Committee](https://osp.od.nih.gov/?p=1530) |
| Medical claims | A product meant to diagnose disease is a [medical device](https://fda.gov/medical-devices/classify-your-medical-device/product-medical-device) | FDA |
| Air cleaning claims | UV lights that claim to kill viruses are [pesticide devices](https://www.epa.gov/node/257113) | EPA |
| UV-C exposure | Keep UV-C shielded in ducts or enclosed units | Facility safety officer |
| Computer security | Computer Fraud and Abuse Act: no access without permission | School IT or security office |
| People and data | Human subjects rules | Institutional Review Board |

## Ethics

- **Privacy:** room air only; no cameras, microphones or health records.
- **False alarms:** alerts say "increase ventilation", not "someone is sick".
- **Fairness:** a low-cost unit for schools and clinics that can't afford building-wide systems.
- **Misuse:** detection and air cleaning only; no biological agents; defensive security only.
- **Honesty:** presented as a concept, crediting existing work, with no claims of tested performance.

## Safety of what has been built

| Part | Why it is safe and legal |
| --- | --- |
| Simulation and biosensor models (`aerimune/`) | Software only; mathematical models with illustrative numbers |
| Building hub (`aerimune/hub.py`) | Listens on the local computer by default; accepts only registered, signed readings; defends only the owner's own devices |
| Room-unit prototype (`firmware/room-unit/`) | USB 5 V only, CO2 sensor and a fan; no mains wiring, no UV-C, no biological material |
| Glucose bench demo (`docs/bench-demo-glucose.md`) | Food-grade glucose and over-the-counter test strips; no blood, no pathogens; done with a teacher present |

Anything beyond this, such as building a real virus-sensing cartridge, needs a licensed partner lab and its Institutional Biosafety Committee.
