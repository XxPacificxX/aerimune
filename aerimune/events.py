"""A simple in-memory event log shared by every part of the system."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Event:
    tick: int
    level: str  # "info", "alert", "security", "recovered"
    room: str
    message: str


@dataclass
class EventLog:
    events: List[Event] = field(default_factory=list)

    def add(self, tick: int, level: str, room: str, message: str) -> Event:
        event = Event(tick, level, room, message)
        self.events.append(event)
        return event

    def by_level(self, level: str) -> List[Event]:
        return [e for e in self.events if e.level == level]

    def __iter__(self):
        return iter(self.events)
