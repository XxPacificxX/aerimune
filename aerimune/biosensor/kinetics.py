"""How a recognition surface fills up over time (Langmuir binding model).

A surface has a fixed number of binding sites. Marker molecules bind at a
rate proportional to their concentration and the free sites, and unbind at
a fixed rate. The fraction of occupied sites, theta, follows:

    d(theta)/dt = k_on * C * (1 - theta) - k_off * theta

At equilibrium theta = C / (C + K_D), where K_D = k_off / k_on.
The values here are illustrative, not measured.
"""

import math
from dataclasses import dataclass


@dataclass
class LangmuirSurface:
    k_on: float = 0.02    # per (unit concentration * second)
    k_off: float = 0.002  # per second
    theta: float = 0.0    # fraction of sites occupied, 0 to 1

    @property
    def k_d(self) -> float:
        """Dissociation constant: the concentration that fills half the sites."""
        return self.k_off / self.k_on

    def equilibrium(self, conc: float) -> float:
        conc = max(0.0, conc)
        return conc / (conc + self.k_d)

    def step(self, conc: float, dt: float = 1.0) -> float:
        """Advance by dt seconds using the exact solution for constant concentration."""
        conc = max(0.0, conc)
        k = self.k_on * conc + self.k_off
        eq = self.k_on * conc / k
        self.theta = eq + (self.theta - eq) * math.exp(-k * dt)
        return self.theta

    def time_to_fraction(self, conc: float, fraction: float = 0.9) -> float:
        """Seconds for a fresh surface to reach `fraction` of its equilibrium signal."""
        k = self.k_on * max(conc, 0.0) + self.k_off
        return -math.log(1 - fraction) / k
