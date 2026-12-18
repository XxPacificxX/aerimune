"""Control the room's air cleaning equipment (simulated actuators).

Safety interlock: UV-C may only run when its enclosure or duct panel is
closed, because direct UV-C light harms skin and eyes.
"""

from dataclasses import dataclass


@dataclass
class ResponseController:
    room: str
    uvc_enclosure_closed: bool = True

    def __post_init__(self):
        self.ventilation = "normal"
        self.hepa = False
        self.uvc = False

    def engage(self) -> list:
        actions = []
        self.ventilation = "boost"
        actions.append("fresh air boosted")
        self.hepa = True
        actions.append("HEPA on")
        if self.uvc_enclosure_closed:
            self.uvc = True
            actions.append("UV-C in duct on")
        else:
            self.uvc = False
            actions.append("UV-C held off: enclosure open")
        return actions

    def release(self) -> list:
        self.ventilation = "normal"
        self.hepa = False
        self.uvc = False
        return ["cleaning off"]

    def set_enclosure(self, closed: bool) -> None:
        self.uvc_enclosure_closed = closed
        if not closed:
            self.uvc = False

    @property
    def active(self) -> bool:
        return self.hepa or self.uvc or self.ventilation == "boost"
