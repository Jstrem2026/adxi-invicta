"""Checks for the deck systems layers (atlaslib/systems.py)."""
import math
import unittest
from types import SimpleNamespace

import numpy as np
from shapely.geometry import box

from atlaslib import systems as SY


def fake_deck(floor):
    return SimpleNamespace(S=SY.spec(), floor=floor)


class WalkGridTest(unittest.TestCase):
    def test_straight_walk_is_true_length(self):
        D = fake_deck(box(0, 0, 1.0, 0.2))
        g = SY.WalkGrid(D, box(5, 5, 6, 6), box(5, 5, 6, 6))
        seeds = np.zeros(g.ok.shape, dtype=bool)
        seeds[4, 0] = True
        d = g.distance(seeds, 800)
        self.assertAlmostEqual(float(d[4, 20]), 500.0, delta=1.0)

    def test_diagonal_walk_within_three_percent(self):
        D = fake_deck(box(0, 0, 0.5, 0.5))
        g = SY.WalkGrid(D, box(5, 5, 6, 6), box(5, 5, 6, 6))
        seeds = np.zeros(g.ok.shape, dtype=bool)
        seeds[0, 0] = True
        d = g.distance(seeds, 800)
        true = math.hypot(300, 175)
        self.assertLess(abs(float(d[7, 12]) - true) / true, 0.03)

    def test_hazard_blocks_the_walk(self):
        D = fake_deck(box(0, 0, 1.0, 0.2))
        wall = box(0.49, -0.1, 0.51, 0.3)   # a freight road right across
        g = SY.WalkGrid(D, wall, box(5, 5, 6, 6))
        seeds = np.zeros(g.ok.shape, dtype=bool)
        seeds[4, 0] = True
        d = g.distance(seeds, 800)
        self.assertTrue(math.isinf(float(d[4, 30])))
        # a pedestrian bridge over it opens the walk again
        from shapely.geometry import LineString
        g2 = SY.WalkGrid(D, wall, box(5, 5, 6, 6), [LineString([(0.45, 0.1), (0.55, 0.1)]).buffer(0.015)])
        d2 = g2.distance(seeds, 800)
        self.assertFalse(math.isinf(float(d2[4, 30])))


class SpecTest(unittest.TestCase):
    def test_targets_are_saved(self):
        t = SY.spec()["deck_targets"]["5"]
        self.assertEqual((t["residents"], t["daily_transients"], t["peak_occupants"]), (180000, 25000, 205000))

    def test_walk_radii(self):
        w = SY.spec()["walk"]
        self.assertEqual((w["near_m"], w["far_m"]), (400, 750))


if __name__ == "__main__":
    unittest.main()
