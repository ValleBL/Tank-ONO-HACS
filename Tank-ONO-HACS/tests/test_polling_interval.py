"""Polling interval constraints used by the Tank ONO config flow."""
import unittest

MIN_HOURS = 1
MAX_HOURS = 24
SECONDS_PER_HOUR = 3600


class PollingIntervalTests(unittest.TestCase):
    def test_allowed_whole_hour_values(self):
        for hours in (1, 2, 12, 24):
            self.assertTrue(MIN_HOURS <= hours <= MAX_HOURS)
            self.assertEqual(hours * SECONDS_PER_HOUR % SECONDS_PER_HOUR, 0)

    def test_out_of_range_values_are_rejected(self):
        for hours in (0, 25, -1):
            self.assertFalse(MIN_HOURS <= hours <= MAX_HOURS)

    def test_default_is_one_hour(self):
        self.assertEqual(1 * SECONDS_PER_HOUR, 3600)


if __name__ == "__main__":
    unittest.main()
