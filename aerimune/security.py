"""Protect layer: defensive security for devices the owner controls.

- Firmware check: each sensor's software must carry a valid signature.
- Device allowlist: only registered devices may join the network.
- Signed readings: each reading carries a tag so tampered data is rejected.

HMAC-SHA256 with a shared key keeps this demo dependency-free. A real product
would use public-key signatures (for example Ed25519) and a hardware secure element.
"""

import hashlib
import hmac
import json
from dataclasses import dataclass, field
from typing import Dict, Set


def _tag(key: bytes, payload: bytes) -> str:
    return hmac.new(key, payload, hashlib.sha256).hexdigest()


@dataclass
class FirmwareVerifier:
    signing_key: bytes

    def sign(self, firmware: bytes) -> str:
        return _tag(self.signing_key, firmware)

    def verify(self, firmware: bytes, signature: str) -> bool:
        return hmac.compare_digest(self.sign(firmware), signature)


@dataclass
class DeviceRegistry:
    allowed: Set[str] = field(default_factory=set)
    blocked_attempts: int = 0

    def register(self, device_id: str) -> None:
        self.allowed.add(device_id)

    def admit(self, device_id: str) -> bool:
        if device_id in self.allowed:
            return True
        self.blocked_attempts += 1
        return False


@dataclass
class ReadingSigner:
    keys: Dict[str, bytes] = field(default_factory=dict)

    def add_device(self, device_id: str, key: bytes) -> None:
        self.keys[device_id] = key

    @staticmethod
    def _payload(device_id: str, tick: int, index: float) -> bytes:
        return json.dumps({"d": device_id, "t": tick, "i": index}, sort_keys=True).encode()

    def sign(self, device_id: str, tick: int, index: float) -> str:
        return _tag(self.keys[device_id], self._payload(device_id, tick, index))

    def verify(self, device_id: str, tick: int, index: float, tag: str) -> bool:
        key = self.keys.get(device_id)
        if key is None:
            return False
        return hmac.compare_digest(_tag(key, self._payload(device_id, tick, index)), tag)
