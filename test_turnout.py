import unittest

from bench import step
from turnout import Trial


class TurnoutTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.t = Trial(clock=lambda: self.now)
        self.t.bind()

    def sample(self, points="reverse", block="clear"):
        self.t.observe("points", points)
        self.t.observe("block", block)

    def request(self):
        self.sample("normal")
        self.t.request("siding")

    def accepted(self):
        self.request()
        self.t.acknowledge(1, 1)

    def blocked(self):
        with self.assertRaises(ValueError):
            self.t.start()
        with self.assertRaises(ValueError):
            self.t.request("main")
        self.assertEqual(self.t.route, "siding")

    def test_unknown_or_occupied_cannot_throw(self):
        for points, block in [("unknown", "clear"), ("normal", "occupied"),
                              ("normal", "unknown")]:
            self.sample(points, block)
            with self.assertRaises(ValueError):
                self.t.request("main")

    def test_ack_and_pre_ack_samples_are_insufficient(self):
        self.request()
        self.sample()
        self.blocked()
        self.t.acknowledge(1, 1)
        self.assertEqual(self.t.read("points"), "unknown")
        with self.assertRaises(ValueError):
            self.t.report(1, 1, "points", 8, "reverse")
        self.blocked()

    def test_stuck_or_occupied(self):
        self.accepted()
        self.sample("normal")
        self.blocked()
        self.sample(block="occupied")
        self.blocked()
        self.sample(block="unknown")
        self.blocked()
        self.sample()
        self.t.start()

    def test_each_sensor_expires_independently(self):
        self.accepted()
        self.sample()
        self.now = 9
        self.t.observe("points", "reverse")
        self.now = 10
        self.assertEqual(self.t.reason(), "block unknown")
        self.blocked()
        self.now = 19
        self.t.observe("block", "clear")
        self.assertEqual(self.t.reason(), "points unknown")
        self.blocked()

    def test_duplicate_cannot_refresh_and_old_clear_cannot_override(self):
        self.accepted()
        self.sample()
        self.t.observe("block", "occupied")
        self.now = 9
        for seq in (1, 2):
            with self.assertRaises(ValueError):
                self.t.report(1, 2, "block", seq, "clear")
        self.assertEqual(self.t.read("block"), "occupied")
        self.now = 10
        self.assertEqual(self.t.read("block"), "unknown")

    def test_missing_ack_needs_explicit_recovery(self):
        self.request()
        self.now = 5
        self.sample()
        with self.assertRaises(ValueError):
            self.t.release()
        self.now = 10
        self.blocked()
        with self.assertRaises(ValueError):
            self.t.acknowledge(1, 1)
        with self.assertRaises(ValueError):
            self.t.release()
        self.sample()
        self.t.release()
        self.t.request("main")
        with self.assertRaises(ValueError):
            self.t.acknowledge(1, 1)
        self.t.acknowledge(1, 2)
        self.sample("normal")
        self.t.start()

    def test_loss_during_run_preserves_reservation(self):
        self.accepted()
        self.sample()
        self.t.start()
        self.sample(block="occupied")
        self.now = 11
        with self.assertRaises(ValueError):
            self.t.report(1, 2, "block", 5, "clear")
        with self.assertRaises(ValueError):
            self.t.release()
        self.blocked()
        self.sample()
        self.t.release()
        self.t.request("main")

    def test_reconnect_never_resumes(self):
        self.accepted()
        self.sample()
        self.t.disconnect()
        self.blocked()
        self.t.bind()
        with self.assertRaises(ValueError):
            self.t.report(1, 2, "block", 9, "clear")
        with self.assertRaises(ValueError):
            self.t.release()
        self.sample()
        self.blocked()
        self.t.release()

    def test_rfid_cannot_clear_block(self):
        self.accepted()
        self.sample(block="occupied")
        self.assertIn("rejected", step(self.t, "report 1 2 rfid 5 clear"))
        self.blocked()
