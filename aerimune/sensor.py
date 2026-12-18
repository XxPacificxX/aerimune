"""Simulated biosensor cartridge.

The real cartridge (see docs/biosensor-design.md) turns a binding event on its
surface into a small electrical current. This module simulates that current
from a hidden "true" airborne level, adds realistic noise and drift, and
converts it back into a 0-100 signal index with a calibration curve.
"""

import math
import random
from dataclasses import dataclass, field


@dataclass
class Calibration:
    """Maps raw current (nanoamps) to a 0-100 signal index.

    A saturating curve is typical of surface-binding sensors: the response
    rises quickly at first, then levels off as binding sites fill.
    """

    baseline_na: float = 5.0   # current with clean air
    max_na: float = 120.0      # current when the surface is saturated
    half_point: float = 40.0   # true level that gives half of the max response

    def current_for(self, level: float) -> float:
        level = max(0.0, level)
        span = self.max_na - self.baseline_na
        return self.baseline_na + span * level / (level + self.half_point)

    def index_for(self, current_na: float) -> float:
        """0 = clean-air baseline, 100 = saturated sensor surface."""
        span = self.max_na - self.baseline_na
        fraction = (current_na - self.baseline_na) / span
        return min(100.0, max(0.0, 100.0 * fraction))


@dataclass
class SimulatedSensor:
    room: str
    calibration: Calibration = field(default_factory=Calibration)
    noise_na: float = 1.5
    drift_per_tick: float = 0.0
    seed: int = 0

    def __post_init__(self):
        self._rng = random.Random(self.seed)
        self._drift = 0.0
        self.true_level = 0.0      # hidden "real" airborne level, set by the scenario
        self.spike_ticks = 0       # dust or humidity spike that fools one reading
        self.reads = 0

    def read_current(self) -> float:
        self.reads += 1
        self._drift += self.drift_per_tick
        current = self.calibration.current_for(self.true_level)
        current += self._rng.gauss(0, self.noise_na) + self._drift
        if self.spike_ticks > 0:
            current += 0.6 * (self.calibration.max_na - self.calibration.baseline_na)
            self.spike_ticks -= 1
        return max(0.0, current)

    def read_index(self) -> float:
        return round(self.calibration.index_for(self.read_current()), 1)
