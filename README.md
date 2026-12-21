<p align="center"><img src="brand/banner.svg" alt="Aerimune: an immune system for a room" width="100%"></p>

<p align="center">
<a href="https://xxpacificxx.github.io/aerimune/demo/"><b>Try the live demo</b></a> ·
<a href="https://xxpacificxx.github.io/aerimune/"><b>Project website</b></a> ·
<a href="report/Aerimune-report.pdf"><b>Read the report</b></a> ·
<a href="report/Aerimune-pharmacy-brief.pdf"><b>Pharmacy brief</b></a>
</p>

Aerimune is a student research concept: a small unit that senses airborne viruses early, confirms what it sees, and cleans a room's air before an outbreak grows. *Aerimune* = *aero* (air) + *immune*.

> Concept stage. All demo data is simulated. Not a medical device.

## The problem: shared air spreads illness first

Flu, COVID-19 and RSV spread mostly through indoor air, often before anyone feels sick. Most rooms have no way to notice rising viral material, so they react only after people fall ill.

| About 5 min | 25 | 1 room |
| :---: | :---: | :---: |
| Time to a result in a published university air-monitor prototype | Airborne threats ARPA-H's BRAVE project aims to detect in buildings | Aerimune's focus: a small, affordable unit for classrooms and clinics |

---

## Chapter 1 · Biology
### A cartridge that recognises one virus marker

Inside a sealed, disposable cartridge, a surface coated with ready-made recognition molecules catches a specific viral marker from sampled air and ignores everything else.

- **Recognition:** antibody fragments (nanobodies) or aptamers, bought from licensed suppliers.
- **No living cells:** "living" describes how the system behaves, not what it contains.
- **Lab work stays with labs:** any testing is done by a licensed partner lab under its own biosafety approvals.

Code: [`aerimune/biosensor/kinetics.py`](aerimune/biosensor/kinetics.py) models how the surface fills up over time. The design is in [`docs/biosensor-design.md`](docs/biosensor-design.md).

## Chapter 2 · Chemistry
### Binding becomes a tiny electric current

When the marker binds, a chemical reaction at an electrode changes the current flowing through it, measured in nanoamps. A calibration curve turns that current into a 0 to 100 signal the software can act on.

- **Electrochemical readout:** a potentiostat chip reads the electrode, the same idea behind glucose meters.
- **A curve that levels off:** as binding sites fill, the signal saturates, so the scale is calibrated, not linear.
- **Room chemistry next:** a later version could add CO<sub>2</sub> and gas sensors to flag poor ventilation or chemical spills.

Code: [`calibration.py`](aerimune/biosensor/calibration.py) fits the curve from standards. [`analysis.py`](aerimune/biosensor/analysis.py) works out the detection limit, drift correction and cartridge health. Try it with a safe [glucose test-strip classroom demo](docs/bench-demo-glucose.md).

## Chapter 3 · Technology
### Three tiers, signed from end to end

Each room unit signs every reading. A building hub on the school's network confirms readings and drives the equipment, and a dashboard shows staff what is happening.

| Tier | What it does | Code |
| --- | --- | --- |
| **Room unit** | Cartridge, microcontroller, secure element, fan, damper and UV-C relays | [`firmware/room-unit/`](firmware/room-unit), [`sensor.py`](aerimune/sensor.py), [`response.py`](aerimune/response.py) |
| **Building hub** | Confirms readings, switches cleaning, spots trends across rooms | [`hub.py`](aerimune/hub.py), [`decision.py`](aerimune/decision.py), [`learning.py`](aerimune/learning.py) |
| **Dashboard** | Room status, event log and early warnings | [`site/demo/index.html`](site/demo/index.html) |
| **Protect** | Signed firmware, a device allowlist and signed readings. Defensive only | [`security.py`](aerimune/security.py) |

Full details: [`docs/architecture.md`](docs/architecture.md).

---

## The loop, step by step

<p align="center"><img src="brand/loop.svg" alt="Sense, decide, respond, learn, with a protect layer" width="100%"></p>

1. **Sense:** the cartridge reads the air every few seconds and signs each reading.
2. **Decide:** two high readings in a row are needed, so a dust spike never triggers an alarm.
3. **Respond:** fresh air goes up, HEPA turns on, and UV-C runs only inside a closed duct.
4. **Learn:** when several rooms rise together, the building gets an early warning.

If a sensor's software fails its signature check, it is isolated until verified software is restored.

## Safe and legal by design

The project is design, writing and simulation only: no live viruses, no engineered organisms, no testing on people and no medical claims.

- **Biosafety:** any lab work goes through a university Institutional Biosafety Committee under NIH Guidelines.
- **Medical claims:** none. A product meant to diagnose illness would be an FDA medical device.
- **UV-C:** shielded inside ducts, with an interlock that keeps it off when the enclosure is open. The student prototype has no UV-C at all.
- **Privacy:** room air only. No cameras, microphones or health records.
- **Security:** defensive only, on systems the owner controls.

Full summary: [`docs/safety-and-ethics.md`](docs/safety-and-ethics.md).

## What I'm asking for

| A mentor | A project home | A lab connection |
| --- | --- | --- |
| Review of the design from bioengineering, chemistry, environmental engineering or computer science | An independent study or senior project covering the software and electronics | An introduction to a lab that could evaluate a prototype cartridge with non-infectious control materials |

---

## Run it yourself

Python 3.9 or newer, nothing to install.

```bash
python -m aerimune                 # scripted scenario: outbreak, dust spike, rogue device, tampered firmware
python -m unittest -v              # 26 tests
python -m aerimune.hub             # building hub on 127.0.0.1:8080 (GET /status, POST /reading)
python -m aerimune.biosensor 0:20 50:55 100:98 200:190 400:350   # fit a calibration curve
```

Open [`site/index.html`](site/index.html) in a browser for the project website, or [`site/demo/index.html`](site/demo/index.html) for the interactive dashboard. The `site/` folder is self-contained, so it can be hosted on GitHub Pages or any static host (see [Hosting the website](#hosting-the-website)). To build the real CO2 and fan prototype, see [`firmware/room-unit/`](firmware/room-unit).

## Hosting the website

The `site/` folder holds the website (`index.html`) and the demo (`demo/index.html`). It has no build step, so any static host works. This repo includes a GitHub Actions workflow ([`.github/workflows/pages.yml`](.github/workflows/pages.yml)) that publishes `site/` to GitHub Pages on every push.

To turn it on:

1. GitHub Pages needs either a **public** repo (free) or a GitHub Pro account for a private repo. On Pro, the published website is public even though the code stays private.
2. Go to **Settings > Pages**, and under **Build and deployment** set **Source** to **GitHub Actions**.
3. Push any change to `site/`, or run the workflow from the **Actions** tab.

The site will then be at **https://xxpacificxx.github.io/aerimune/** and the demo at **https://xxpacificxx.github.io/aerimune/demo/**.

## What's in the repo

| Path | What it is |
| --- | --- |
| [`aerimune/`](aerimune) | Python simulation of the whole system |
| [`aerimune/biosensor/`](aerimune/biosensor) | Binding, calibration, detection limit, drift and cartridge health models |
| [`firmware/room-unit/`](firmware/room-unit) | ESP32 firmware and parts list for a safe, low-voltage prototype |
| [`tests/`](tests) | 26 unit tests |
| [`site/`](site) | Project website and the interactive demo (`site/demo/`), ready to host |
| [`docs/`](docs) | Concept brief, architecture, biosensor design, safety and ethics, bench demo |
| [`report/`](report) | Full PDF report, a 2-page pharmacy brief, and the scripts that build them |
| [`brand/`](brand) | Logo, wordmarks for light and dark backgrounds, banner and brand guide |

## Credits

Aerimune builds on and credits existing work, including ARPA-H's [BRAVE project](https://source.washu.edu/2025/10/disrupting-infectious-diseasesas/) and Washington University's [real-time air monitor prototype](https://time.com/6294198/covid-19-air-detector/).
