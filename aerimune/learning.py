"""Learn from trends across rooms.

- A slowly updating baseline per room tracks normal conditions.
- If two or more rooms are rising at once, raise a building-wide early warning.
"""

from collections import deque
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class TrendMonitor:
    window: int = 10
    rise_threshold: float = 8.0
    rooms_for_warning: int = 2
    baseline_weight: float = 0.05
    history: Dict[str, deque] = field(default_factory=dict)
    baseline: Dict[str, float] = field(default_factory=dict)

    def record(self, room: str, index: float, alert: bool) -> None:
        h = self.history.setdefault(room, deque(maxlen=self.window))
        h.append(index)
        # Only learn the baseline from calm periods.
        if not alert:
            old = self.baseline.get(room, index)
            self.baseline[room] = old + self.baseline_weight * (index - old)

    def rising(self, room: str) -> bool:
        h = self.history.get(room)
        if not h or len(h) < self.window:
            return False
        return h[-1] - h[0] > self.rise_threshold

    def early_warning(self) -> bool:
        return sum(self.rising(r) for r in self.history) >= self.rooms_for_warning
