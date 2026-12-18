"""Fit a calibration curve from standards and use it to read unknowns.

Standards are pairs of (known concentration, measured current). The model is
a saturating Langmuir-style curve:

    current = baseline + span * C / (C + K)

Fitting uses a simple search over K with linear least squares for baseline
and span, so no extra libraries are needed.
"""

from dataclasses import dataclass
from typing import List, Sequence, Tuple


@dataclass
class CalibrationFit:
    baseline: float
    span: float
    k: float
    r_squared: float

    def predict_current(self, conc: float) -> float:
        conc = max(0.0, conc)
        return self.baseline + self.span * conc / (conc + self.k)

    def concentration_for(self, current: float) -> float:
        """Invert the curve. Returns inf if the reading is at or above saturation."""
        f = (current - self.baseline) / self.span
        if f <= 0:
            return 0.0
        if f >= 1:
            return float("inf")
        return self.k * f / (1 - f)


def _linear_fit(xs: Sequence[float], ys: Sequence[float]) -> Tuple[float, float]:
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return my, 0.0
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return my - slope * mx, slope


def fit(standards: List[Tuple[float, float]]) -> CalibrationFit:
    if len(standards) < 3:
        raise ValueError("need at least 3 standards")
    concs = [c for c, _ in standards]
    currents = [i for _, i in standards]
    top = max(concs) or 1.0
    best = None
    # Coarse-to-fine search for K on a log scale.
    lo, hi = top / 1000, top * 100
    for _ in range(4):
        steps = 60
        for j in range(steps + 1):
            k = lo * (hi / lo) ** (j / steps)
            g = [c / (c + k) for c in concs]
            b, s = _linear_fit(g, currents)
            sse = sum((b + s * gi - y) ** 2 for gi, y in zip(g, currents))
            if best is None or sse < best[0]:
                best = (sse, b, s, k)
        k = best[3]
        lo, hi = k / 2, k * 2
    sse, b, s, k = best
    my = sum(currents) / len(currents)
    sst = sum((y - my) ** 2 for y in currents) or 1e-12
    return CalibrationFit(baseline=b, span=s, k=k, r_squared=1 - sse / sst)
