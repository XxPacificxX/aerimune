import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from aerimune.biosensor.analysis import CartridgeHealth, drift_corrected, limit_of_detection, performance
from aerimune.biosensor.calibration import fit
from aerimune.biosensor.kinetics import LangmuirSurface
from aerimune.hub import Hub, make_handler


class KineticsTests(unittest.TestCase):
    def test_equilibrium_half_at_kd(self):
        s = LangmuirSurface()
        self.assertAlmostEqual(s.equilibrium(s.k_d), 0.5)

    def test_step_approaches_equilibrium(self):
        s = LangmuirSurface()
        for _ in range(5000):
            s.step(1.0)
        self.assertAlmostEqual(s.theta, s.equilibrium(1.0), places=4)

    def test_higher_concentration_is_faster(self):
        s = LangmuirSurface()
        self.assertLess(s.time_to_fraction(5.0), s.time_to_fraction(0.5))


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        true = lambda c: 5 + 115 * c / (c + 40)
        self.standards = [(c, true(c)) for c in [0, 5, 10, 20, 40, 80, 160]]

    def test_fit_recovers_parameters(self):
        f = fit(self.standards)
        self.assertAlmostEqual(f.k, 40, delta=1)
        self.assertAlmostEqual(f.baseline, 5, delta=0.5)
        self.assertGreater(f.r_squared, 0.999)

    def test_inverse(self):
        f = fit(self.standards)
        self.assertAlmostEqual(f.concentration_for(f.predict_current(25)), 25, delta=0.5)

    def test_needs_three_standards(self):
        with self.assertRaises(ValueError):
            fit([(0, 1), (1, 2)])


class AnalysisTests(unittest.TestCase):
    def test_lod_positive_and_small(self):
        f = fit([(c, 5 + 115 * c / (c + 40)) for c in [0, 5, 10, 20, 40, 80]])
        lod = limit_of_detection([5.0, 5.4, 4.7, 5.2, 4.9], f)
        self.assertTrue(0 < lod < 5)

    def test_drift_correction(self):
        self.assertEqual(drift_corrected(50, 12, 10), 48)

    def test_cartridge_health(self):
        h = CartridgeHealth(new_response=100)
        h.record(90)
        self.assertFalse(h.needs_replacing)
        h.record(60)
        self.assertTrue(h.needs_replacing)

    def test_performance(self):
        self.assertEqual(performance(9, 1, 89, 1), {"sensitivity": 0.9, "specificity": 0.989})


class HubTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()
        cls.hub.register("sensor-01", b"k1", "Room A")
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(cls.hub))
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def post(self, msg):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/reading", data=json.dumps(msg).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def signed(self, tick, index, device="sensor-01"):
        tag = self.hub.signer.sign("sensor-01", tick, index)
        return {"device": device, "tick": tick, "index": index, "tag": tag}

    def test_flow(self):
        self.assertEqual(self.post(self.signed(1, 60.0))[1]["result"], "checking")
        code, body = self.post(self.signed(2, 61.0))
        self.assertEqual(body["result"], "alert_on")
        self.assertTrue(body["commands"]["hepa"])
        # replay of tick 2 is rejected
        self.assertEqual(self.post(self.signed(2, 61.0))[0], 409)
        # tampered value is rejected
        bad = self.signed(3, 10.0)
        bad["index"] = 99.0
        self.assertEqual(self.post(bad)[0], 403)
        # unknown device is rejected
        self.assertEqual(self.post(self.signed(4, 10.0, device="rogue"))[0], 403)
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/status") as r:
            st = json.loads(r.read())
        self.assertEqual(st["rooms"][0]["alert"], True)


if __name__ == "__main__":
    unittest.main()


class FirmwareCompatTests(unittest.TestCase):
    def test_payload_matches_firmware_format(self):
        from aerimune.security import ReadingSigner
        # The ESP32 builds: {"d": "%s", "i": %.1f, "t": %ld}
        for idx in [0.0, 12.5, 45.0, 100.0]:
            c_style = '{"d": "%s", "i": %.1f, "t": %d}' % ("sensor-01", idx, 7)
            self.assertEqual(ReadingSigner._payload("sensor-01", 7, idx).decode(), c_style)
