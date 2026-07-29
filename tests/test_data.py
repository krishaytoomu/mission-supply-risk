import unittest

from mission_supply.data import generate_shipments


class DataTests(unittest.TestCase):
    def test_generation_is_reproducible(self):
        first = generate_shipments(rows=12, seed=9)
        second = generate_shipments(rows=12, seed=9)
        self.assertTrue(first.equals(second))

    def test_values_stay_in_expected_ranges(self):
        frame = generate_shipments(rows=100, seed=4)
        self.assertTrue(frame["supplier_reliability"].between(0, 1).all())
        self.assertTrue(frame["weather_severity"].between(0, 1).all())
        self.assertTrue(frame["part_criticality"].between(1, 5).all())


if __name__ == "__main__":
    unittest.main()
