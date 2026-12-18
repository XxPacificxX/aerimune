"""Quality checks a real sensor needs: detection limit, drift and cartridge health."""

import statistics
from dataclasses import dataclass, field
from typing import List, Sequence

from .calibration import CalibrationFit


def limit_of_detection(blank_currents: Sequence[float], fit: CalibrationFit) -> float:
    """Common rule: the signal must exceed the blank mean by 3 standard deviations."""
    if len(blank_currents) < 2:
        raise ValueError("need at least 2 blank readings")
    threshold = statistics.mean(blank_currents) + 3 * statistics.stdev(blank_currents)
    return fit.concentration_for(threshold)


def drift_corrected(working: float, reference: float, reference_start: float) -> float:
    """Remove drift using a reference electrode that has no recognition molecules.

    Anything that changes the reference (temperature, humidity, ageing) is
    assumed to change the working electrode by the same amount.
    """
    return working - (reference - reference_start)


@dataclass
class CartridgeHealth:
    """Tracks how worn a cartridge is from its built-in check spot.

    The check spot gives a known response when new. When it falls below
    `replace_below` of that value, the cartridge should be swapped.
    """

    new_response: float
    replace_below: float = 0.7
    readings: List[float] = field(default_factory=list)

    def record(self, check_response: float) -> None:
        self.readings.append(check_response)

    @property
    def remaining(self) -> float:
        if not self.readings:
            return 1.0
        return max(0.0, min(1.0, self.readings[-1] / self.new_response))

    @property
    def needs_replacing(self) -> bool:
        return self.remaining < self.replace_below


def performance(true_positive: int, false_positive: int, true_negative: int, false_negative: int) -> dict:
    """Sensitivity and specificity, the two numbers a lab evaluation would report."""
    sens = true_positive / (true_positive + false_negative) if (true_positive + false_negative) else 0.0
    spec = true_negative / (true_negative + false_positive) if (true_negative + false_positive) else 0.0
    return {"sensitivity": round(sens, 3), "specificity": round(spec, 3)}
