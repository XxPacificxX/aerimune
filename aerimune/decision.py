"""Decide when a reading is real.

Two rules keep false alarms down:
1. Confirmation: N readings in a row must be over the alert line.
2. Hysteresis: once on, cleaning stays on until the signal falls well below the line.
"""

from dataclasses import dataclass


@dataclass
class DecisionEngine:
    alert_line: float = 45.0
    confirm_count: int = 2
    release_fraction: float = 0.5

    def __post_init__(self):
        self.over = 0
        self.alert = False

    def update(self, index: float) -> str:
        """Feed one reading. Returns 'alert_on', 'alert_off', 'checking' or 'steady'."""
        if index >= self.alert_line:
            self.over += 1
        else:
            self.over = 0

        if not self.alert and self.over >= self.confirm_count:
            self.alert = True
            return "alert_on"
        if self.alert and index < self.alert_line * self.release_fraction:
            self.alert = False
            return "alert_off"
        if not self.alert and self.over > 0:
            return "checking"
        return "steady"
