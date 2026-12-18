"""Building hub server: accepts signed readings from room units over HTTP.

Run:  python -m aerimune.hub --port 8080
Then: POST /reading  {"device": "sensor-01", "room": "Classroom 101", "tick": 1, "index": 12.5, "tag": "..."}
      GET  /status

Only registered devices with a valid signature are accepted. It binds to
127.0.0.1 by default so it is not exposed to the network by accident.
Uses only the Python standard library.
"""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .decision import DecisionEngine
from .events import EventLog
from .response import ResponseController
from .security import ReadingSigner

MAX_BODY = 4096


class Hub:
    def __init__(self, alert_line: float = 45.0):
        self.signer = ReadingSigner()
        self.alert_line = alert_line
        self.rooms = {}
        self.log = EventLog()
        self.last_tick = {}

    def register(self, device_id: str, key: bytes, room: str) -> None:
        self.signer.add_device(device_id, key)
        self.rooms[device_id] = {
            "room": room,
            "decision": DecisionEngine(alert_line=self.alert_line),
            "response": ResponseController(room=room),
            "index": None,
        }

    def accept(self, msg: dict) -> tuple:
        try:
            device, tick, index, tag = msg["device"], int(msg["tick"]), float(msg["index"]), str(msg["tag"])
        except (KeyError, TypeError, ValueError):
            return 400, {"error": "bad reading"}
        if device not in self.rooms:
            self.log.add(tick, "security", device, "unknown device rejected")
            return 403, {"error": "unknown device"}
        if not self.signer.verify(device, tick, index, tag):
            self.log.add(tick, "security", device, "bad signature rejected")
            return 403, {"error": "bad signature"}
        if tick <= self.last_tick.get(device, -1):
            self.log.add(tick, "security", device, "replayed reading rejected")
            return 409, {"error": "replayed reading"}
        self.last_tick[device] = tick
        r = self.rooms[device]
        r["index"] = index
        result = r["decision"].update(index)
        if result == "alert_on":
            self.log.add(tick, "alert", r["room"], ", ".join(r["response"].engage()))
        elif result == "alert_off":
            r["response"].release()
            self.log.add(tick, "recovered", r["room"], "cleaning off")
        return 200, {"result": result, "commands": self.commands(device)}

    def commands(self, device: str) -> dict:
        resp = self.rooms[device]["response"]
        return {"ventilation": resp.ventilation, "hepa": resp.hepa, "uvc": resp.uvc}

    def status(self) -> dict:
        return {
            "rooms": [
                {"device": d, "room": r["room"], "index": r["index"], "alert": r["decision"].alert, **self.commands(d)}
                for d, r in self.rooms.items()
            ],
            "events": [e.__dict__ for e in list(self.log)[-50:]],
        }


def make_handler(hub: Hub):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, body: dict) -> None:
            data = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/status":
                self._send(200, hub.status())
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/reading":
                return self._send(404, {"error": "not found"})
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > MAX_BODY:
                return self._send(413, {"error": "body too large or empty"})
            try:
                msg = json.loads(self.rfile.read(length))
            except json.JSONDecodeError:
                return self._send(400, {"error": "invalid json"})
            code, body = hub.accept(msg if isinstance(msg, dict) else {})
            self._send(code, body)

        def log_message(self, *args):
            pass

    return Handler


def main() -> None:
    ap = argparse.ArgumentParser(description="Aerimune building hub (demo)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--key", default="demo-key-change-me", help="shared demo key for sensor-01")
    args = ap.parse_args()
    hub = Hub()
    hub.register("sensor-01", args.key.encode(), "Classroom 101")
    print(f"Aerimune hub on http://{args.host}:{args.port}  (GET /status, POST /reading)")
    ThreadingHTTPServer((args.host, args.port), make_handler(hub)).serve_forever()


if __name__ == "__main__":
    main()
