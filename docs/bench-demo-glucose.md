# Safe classroom demo: how a biosensor works, using glucose test strips

The Aerimune cartridge would turn a biological binding event into an electrical signal. A home **glucose meter** works the same way: an enzyme on the strip reacts with glucose and the meter reads the electric current from that reaction. This demo lets you collect real biosensor data and build a calibration curve with the Aerimune code, without any pathogens, blood or lab equipment.

**Do this with a teacher present.** Glucose strips are sold for personal medical use. Here they are used only to demonstrate the sensing principle.

## What you need

- A home glucose meter and test strips (pharmacy)
- Glucose (dextrose) powder or glucose tablets. **Not table sugar:** the strips react to glucose, not sucrose.
- Clean water, five clean cups, a measuring spoon, and a kitchen scale that reads to 0.1 g if you have one

## Safety

- **No blood and no finger pricks.** Use only the glucose solutions you make. Don't use the lancet that comes with the meter.
- Food-grade ingredients only. Don't drink the solutions once they've touched the strips.
- Throw used strips away in normal trash, and wash your hands afterwards.
- Never use this meter for anyone's health decisions once it has been used for the demo.

## Steps

1. Make five solutions. 1 gram of glucose in 1 litre of water is about 100 mg/dL, the unit meters use:
   - 0 g/L (plain water)
   - 0.5 g/L (about 50 mg/dL)
   - 1 g/L (about 100 mg/dL)
   - 2 g/L (about 200 mg/dL)
   - 4 g/L (about 400 mg/dL)
2. Test each solution three times with a fresh strip, and write down the meter readings. A reading of "LO" or "HI" means the value is outside what the meter can read; write that down too.
3. Average the three readings for each solution.
4. Fit the calibration curve with the Aerimune code, using `concentration:average` pairs:

   ```
   python -m aerimune.biosensor 0:20 50:55 100:98 200:190 400:350
   ```

   (Those numbers are only an example. Use your own.)

## What to look for

- **The curve:** readings should rise with concentration. In a real biosensor the curve flattens at high levels because the reacting surface gets used up.
- **The spread:** how much do the three repeats differ? That spread sets the **limit of detection**, the smallest amount the sensor can reliably tell apart from plain water (`aerimune/biosensor/analysis.py`).
- **Water vs blood:** strips are calibrated for blood, so readings in water won't match the label exactly. That is a real lesson: every biosensor must be calibrated in the sample it will actually measure, which for Aerimune is collected air.

## How this connects to Aerimune

| Glucose strip | Aerimune cartridge (concept) |
| --- | --- |
| Enzyme reacts with glucose | Recognition molecules bind a viral marker |
| Meter reads a current | Potentiostat reads a current in nanoamps |
| Calibration in the factory | Calibration curve fitted from standards by a partner lab |
| One sample, one strip | Continuous air sampling, cartridge swapped on a schedule |
