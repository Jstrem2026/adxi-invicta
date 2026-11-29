import unittest

from atlaslib import drones as DR


class DroneTests(unittest.TestCase):
    def test_split_adds_up(self):
        for total, w in [(1123, [1] * 22), (8454, [750, 100]), (20000, [200, 240, 520]), (0, [1, 2])]:
            out = DR.split(total, w)
            self.assertEqual(sum(out), total)
            self.assertTrue(max(out) - min(out) <= 1 or len(set(w)) > 1)

    def test_class_totals_match_canon(self):
        d = DR.load()
        got = {}
        for t in d["types"]:
            got[t["class"]] = got.get(t["class"], 0) + t["complement"]
        self.assertEqual(got, {c["key"]: c["complement"] for c in d["classes"]})
        self.assertEqual(sum(got.values()), 260000)

    def test_size_text_us_first(self):
        self.assertEqual(DR.size_text([14, 4.5, 5]), "46 × 15 × 16 ft (14 × 4.5 × 5 m)")


if __name__ == "__main__":
    unittest.main()
