import unittest

from aerimune.decision import DecisionEngine
from aerimune.learning import TrendMonitor
from aerimune.response import ResponseController
from aerimune.security import DeviceRegistry, FirmwareVerifier, ReadingSigner
from aerimune.sensor import Calibration, SimulatedSensor
from aerimune.system import Building


class SensorTests(unittest.TestCase):
    def test_clean_air_reads_low(self):
        s = SimulatedSensor(room="r", seed=1)
        self.assertLess(max(s.read_index() for _ in range(50)), 10)

    def test_higher_level_reads_higher(self):
        c = Calibration()
        self.assertLess(c.index_for(c.current_for(10)), c.index_for(c.current_for(60)))


class DecisionTests(unittest.TestCase):
    def test_single_spike_does_not_alert(self):
        d = DecisionEngine(alert_line=45, confirm_count=2)
        self.assertEqual(d.update(90), "checking")
        self.assertEqual(d.update(5), "steady")
        self.assertFalse(d.alert)

    def test_two_high_readings_alert_then_release(self):
        d = DecisionEngine(alert_line=45, confirm_count=2)
        d.update(60)
        self.assertEqual(d.update(60), "alert_on")
        self.assertEqual(d.update(30), "steady")  # hysteresis keeps it on
        self.assertEqual(d.update(10), "alert_off")


class ResponseTests(unittest.TestCase):
    def test_uvc_interlock(self):
        r = ResponseController(room="r", uvc_enclosure_closed=False)
        actions = r.engage()
        self.assertFalse(r.uvc)
        self.assertTrue(r.hepa)
        self.assertIn("UV-C held off: enclosure open", actions)

    def test_opening_enclosure_turns_uvc_off(self):
        r = ResponseController(room="r")
        r.engage()
        r.set_enclosure(False)
        self.assertFalse(r.uvc)


class LearningTests(unittest.TestCase):
    def test_early_warning_needs_two_rooms(self):
        t = TrendMonitor(window=5, rise_threshold=5)
        for i in range(5):
            t.record("a", i * 5, False)
            t.record("b", 1, False)
        self.assertFalse(t.early_warning())
        for i in range(5):
            t.record("b", i * 5, False)
        self.assertTrue(t.early_warning())


class SecurityTests(unittest.TestCase):
    def test_firmware(self):
        v = FirmwareVerifier(b"k")
        sig = v.sign(b"good")
        self.assertTrue(v.verify(b"good", sig))
        self.assertFalse(v.verify(b"bad", sig))

    def test_registry_blocks_unknown(self):
        reg = DeviceRegistry()
        reg.register("sensor-01")
        self.assertTrue(reg.admit("sensor-01"))
        self.assertFalse(reg.admit("rogue"))
        self.assertEqual(reg.blocked_attempts, 1)

    def test_tampered_reading_rejected(self):
        s = ReadingSigner()
        s.add_device("d", b"key")
        tag = s.sign("d", 1, 20.0)
        self.assertTrue(s.verify("d", 1, 20.0, tag))
        self.assertFalse(s.verify("d", 1, 90.0, tag))
        self.assertFalse(s.verify("unknown", 1, 20.0, tag))


class BuildingTests(unittest.TestCase):
    def make(self):
        b = Building(seed=3)
        for n in ["A", "B", "C"]:
            b.add_room(n)
        return b

    def test_outbreak_triggers_and_clears(self):
        b = self.make()
        b.set_level("A", 60)
        b.run(4)
        self.assertTrue(b.rooms["A"].decision.alert)
        self.assertTrue(b.rooms["A"].response.hepa)
        b.run(40)
        self.assertFalse(b.rooms["A"].decision.alert)

    def test_dust_spike_is_ignored(self):
        b = self.make()
        b.run(3)
        b.dust_spike("B")
        b.run(5)
        self.assertEqual([e for e in b.log if e.level == "alert"], [])

    def test_tampered_firmware_isolates_sensor(self):
        b = self.make()
        b.tamper_firmware("C")
        b.run(1)
        self.assertTrue(b.rooms["C"].isolated)
        b.restore_firmware("C")
        b.run(1)
        self.assertFalse(b.rooms["C"].isolated)

    def test_unknown_device_blocked(self):
        b = self.make()
        self.assertFalse(b.device_tries_to_join("rogue"))
        self.assertEqual(len(b.log.by_level("security")), 1)


if __name__ == "__main__":
    unittest.main()
