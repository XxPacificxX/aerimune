"""Fit a calibration curve from your own bench numbers.

    python -m aerimune.biosensor 0:20 50:55 100:98 200:190 400:350

Each pair is known_concentration:reading. Prints the fitted curve and how
well it matches.
"""

import sys

from .calibration import fit


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    pairs = []
    for a in argv:
        c, r = a.split(":")
        pairs.append((float(c), float(r)))
    f = fit(pairs)
    print(f"baseline = {f.baseline:.2f}   span = {f.span:.2f}   K = {f.k:.2f}   R^2 = {f.r_squared:.4f}")
    print("\nknown   measured   curve")
    for c, r in pairs:
        print(f"{c:>6g}   {r:>8g}   {f.predict_current(c):>6.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
