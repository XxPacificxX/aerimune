"""Wire the parts together: one Room per sensor, one Building for the whole site."""

import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .decision import DecisionEngine
from .events import EventLog
from .learning import TrendMonitor
from .response import ResponseController
from .security import DeviceRegistry, FirmwareVerifier, ReadingSigner
from .sensor import SimulatedSensor

GOOD_FIRMWARE = b"aerimune-sensor-firmware-v0.1"


@dataclass
class Room:
    name: str
    sensor: SimulatedSensor
    decision: DecisionEngine
    response: ResponseController
    device_id: str
    firmware: bytes = GOOD_FIRMWARE
    firmware_sig: str = ""
    isolated: bool = False
    last_index: Optional[float] = None


@dataclass
class Building:
    alert_line: float = 45.0
    seed: int = 1
    rooms: Dict[str, Room] = field(default_factory=dict)
    log: EventLog = field(default_factory=EventLog)
    trends: TrendMonitor = field(default_factory=TrendMonitor)

    def __post_init__(self):
        # Demo keys derived from the seed. Real keys live in secure hardware.
        self._fw = FirmwareVerifier(hashlib.sha256(b"fw-%d" % self.seed).digest())
        self.registry = DeviceRegistry()
        self.signer = ReadingSigner()
        self.tick = 0
        self._warning = False

    def add_room(self, name: str) -> Room:
        n = len(self.rooms)
        device_id = f"sensor-{n + 1:02d}"
        room = Room(
            name=name,
            sensor=SimulatedSensor(room=name, seed=self.seed * 100 + n),
            decision=DecisionEngine(alert_line=self.alert_line),
            response=ResponseController(room=name),
            device_id=device_id,
        )
        room.firmware_sig = self._fw.sign(room.firmware)
        self.registry.register(device_id)
        self.signer.add_device(device_id, hashlib.sha256(device_id.encode() + b"%d" % self.seed).digest())
        self.rooms[name] = room
        return room

    # --- scenario hooks -------------------------------------------------
    def set_level(self, room: str, level: float) -> None:
        self.rooms[room].sensor.true_level = level

    def dust_spike(self, room: str) -> None:
        self.rooms[room].sensor.spike_ticks = 1
        self.log.add(self.tick, "info", room, "dust spike in the air (simulated)")

    def tamper_firmware(self, room: str) -> None:
        self.rooms[room].firmware = b"modified-firmware"

    def restore_firmware(self, room: str) -> None:
        r = self.rooms[room]
        r.firmware = GOOD_FIRMWARE
        r.firmware_sig = self._fw.sign(GOOD_FIRMWARE)

    def device_tries_to_join(self, device_id: str) -> bool:
        ok = self.registry.admit(device_id)
        if not ok:
            self.log.add(self.tick, "security", "-", f"unknown device {device_id} blocked")
        return ok

    # --- main loop ------------------------------------------------------
    def step(self) -> None:
        self.tick += 1
        for r in self.rooms.values():
            self._step_room(r)
        warning = self.trends.early_warning()
        if warning and not self._warning:
            self.log.add(self.tick, "alert", "building", "early warning: signal rising in more than one room")
        self._warning = warning

    def _step_room(self, r: Room) -> None:
        fw_ok = self._fw.verify(r.firmware, r.firmware_sig)
        if not fw_ok and not r.isolated:
            r.isolated = True
            if r.decision.alert:
                r.decision.alert = False
                r.response.release()
            self.log.add(self.tick, "security", r.name, "firmware signature failed: sensor isolated")
        elif fw_ok and r.isolated:
            r.isolated = False
            r.decision.__post_init__()
            self.log.add(self.tick, "recovered", r.name, "verified firmware restored: sensor back online")
        if r.isolated:
            r.last_index = None
            return

        index = r.sensor.read_index()
        tag = self.signer.sign(r.device_id, self.tick, index)
        if not self.accept_reading(r.device_id, self.tick, index, tag):
            return
        r.last_index = index
        result = r.decision.update(index)
        if result == "alert_on":
            actions = r.response.engage()
            self.log.add(self.tick, "alert", r.name, f"confirmed high signal ({index}): " + ", ".join(actions))
        elif result == "alert_off":
            r.response.release()
            self.log.add(self.tick, "recovered", r.name, f"air back to normal ({index}): cleaning off")
        elif result == "checking" and r.decision.over == 1:
            self.log.add(self.tick, "info", r.name, f"one high reading ({index}): waiting to confirm")
        self.trends.record(r.name, index, r.decision.alert)

        # Cleaning lowers the real airborne level in the simulation.
        if r.response.active:
            r.sensor.true_level *= 0.85

    def accept_reading(self, device_id: str, tick: int, index: float, tag: str) -> bool:
        if not self.signer.verify(device_id, tick, index, tag):
            self.log.add(tick, "security", device_id, "reading failed its signature: rejected")
            return False
        return True

    def run(self, ticks: int) -> None:
        for _ in range(ticks):
            self.step()

    def status(self) -> List[dict]:
        return [
            {
                "room": r.name,
                "index": r.last_index,
                "alert": r.decision.alert,
                "ventilation": r.response.ventilation,
                "hepa": r.response.hepa,
                "uvc": r.response.uvc,
                "isolated": r.isolated,
            }
            for r in self.rooms.values()
        ]
