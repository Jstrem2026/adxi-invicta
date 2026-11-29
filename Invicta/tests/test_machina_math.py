"""Deck 6 engineering math: the canon sheets must agree with each other (Sheet S6 section 6 against blueprint Sheet 6)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import machina_math as M  # noqa: E402


class MachinaMath(unittest.TestCase):
    def setUp(self):
        self.c = {c["id"]: c for c in M.calcs()}

    def test_power_budget_matches_canon(self):
        d = self.c["A1"]["data"]
        self.assertEqual(d["budget_gw"], 150)
        self.assertAlmostEqual(d["deck6_gw"], 9.07, places=2)
        got = {n: v for n, _, v in d["rows"]}
        for name, s6 in (("Gravity plates", 5.64), ("Homes, hotels and services", 1.58), ("Air, water and cooling", 1.41),
                         ("Computing and sensors", 0.44)):
            self.assertAlmostEqual(got[name], s6, places=2, msg=name)

    def test_every_input_has_a_source(self):
        for c in self.c.values():
            for name, value, source in c["inputs"]:
                self.assertTrue(source, "%s: %s has no source" % (c["id"], name))

    def test_physics_spot_checks(self):
        self.assertAlmostEqual(self.c["B2"]["data"]["gamma_099"], 7.089, places=2)
        self.assertAlmostEqual(self.c["A6"]["data"]["deck_year_kg"], 3.18, delta=0.02)


if __name__ == "__main__":
    unittest.main()
