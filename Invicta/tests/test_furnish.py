"""Furniture never stands in front of a door, and never cuts one door of a room off from another
(Jordan, 28 Nov 2026: a counter stood "right in front of the door")."""
import json
import os
import unittest

from atlaslib import fabric as FB
from atlaslib import furnish as FU

MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "models")


class Furnish(unittest.TestCase):
    def plan(self, bid):
        with open(os.path.join(MODELS, "D5-port-of-arrivals-%s.json" % bid), encoding="utf-8") as f:
            m = json.load(f)
        extra, _ = FB.build(m)
        return m, extra

    def test_door_zones_and_ways_through_stay_clear(self):
        for bid in ("P2-16", "P2-01", "P6-12"):   # police post, Hall of Arrivals, a hotel
            m, extra = self.plan(bid)
            furn, rep = FU.furnish(m, extra)
            self.assertGreater(rep["items"], 100, bid)
            blocked, cut = FU.check(m, extra, furn)
            self.assertEqual(blocked, [], bid)
            self.assertEqual(cut, [], bid)

    def test_the_check_finds_furniture_in_a_doorway(self):
        m, extra = self.plan("P2-01")
        orig = FU.room_doors
        FU.room_doors = lambda P, doors: []        # furnish as before the fix: no door zones kept clear
        try:
            furn, _ = FU.furnish(m, extra)
        finally:
            FU.room_doors = orig
        blocked, _ = FU.check(m, extra, furn)
        self.assertGreater(len(blocked), 0)

    def test_a_door_zone_is_five_feet_deep_on_both_sides(self):
        z = FU.door_zone([[0, 0], [1.0, 0]], 1.0)
        x0, y0, x1, y1 = z.bounds
        self.assertAlmostEqual(y1 - y0, 2 * 1.52, places=2)
        self.assertAlmostEqual(x1 - x0, 1.0 + 2 * 0.3, places=2)


if __name__ == "__main__":
    unittest.main()
