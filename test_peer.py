# SPDX-License-Identifier: GPL-3.0-only
import unittest

from peer import Channel


class ChannelTests(unittest.TestCase):
    def setUp(self):
        self.points = Channel(1, {"turnout": "Summit"}, "normal")
        self.throw = {"request": 3, "position": "reverse"}

    def test_repeat_does_not_restart_delay(self):
        c = self.points
        c.receive(self.throw, 0, 2)
        self.assertEqual(c.report(0), {"number": 1, "ack": 3, "value": "unknown"})
        c.receive(self.throw, 1, 2)
        self.assertEqual(c.report(2), {"number": 1, "ack": 3, "value": "reverse"})
        c.receive({}, 3, 2)
        self.assertEqual(c.report(3), {"number": 1, "value": "reverse"})

    def test_stuck_requires_new_throw(self):
        c = self.points
        c.set("stuck")
        c.receive(self.throw, 0, 1)
        self.assertEqual(c.report(1)["value"], "normal")
        c.set("free")
        c.receive(self.throw, 2, 1)
        self.assertEqual(c.report(4)["value"], "normal")
        c.receive(dict(self.throw, request=4), 4, 1)
        self.assertEqual(c.report(5)["value"], "reverse")

    def test_missing_detection_and_wrong_channel_type(self):
        detector = Channel(2, {"block": "North", "section": "Curve"})
        self.assertEqual(detector.report(0)["value"], "unknown")
        detector.set("lost")
        detector.set("occupied")
        self.assertEqual(detector.report(1)["value"], "unknown")
        detector.set("restore")
        self.assertEqual(detector.report(2)["value"], "occupied")
        with self.assertRaises(ValueError):
            detector.set("normal")
        with self.assertRaises(ValueError):
            self.points.set("clear")
