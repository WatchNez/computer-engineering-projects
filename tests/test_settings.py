"""Validate configuration before starting the simulation."""

import math
import unittest

from knocklock.settings import Settings


class SettingsTests(unittest.TestCase):
    def test_default_settings_are_valid(self):
        settings = Settings()
        self.assertEqual(settings.reference_intervals, (0.2, 0.4, 0.2))
        self.assertEqual(settings.failed_attempt_limit, 3)

    def test_reference_is_immutable_after_construction(self):
        original = [0.25, 0.5, 0.25]
        settings = Settings(reference_intervals=original)
        original[0] = 99
        self.assertEqual(settings.reference_intervals, (0.25, 0.5, 0.25))

    def test_invalid_reference_patterns_are_rejected(self):
        for reference in (None, (), (0.1,), (0, 0.2), (-0.1, 0.2),
                          (math.nan, 0.2), (math.inf, 0.2), (True, 0.2),
                          ("0.1", 0.2)):
            with self.subTest(reference=reference):
                with self.assertRaises(ValueError):
                    Settings(reference_intervals=reference)

    def test_invalid_tolerance_is_rejected(self):
        for tolerance in (-0.1, 1.0, 1.1, math.nan, math.inf, 10**400, True, "0.25", None):
            with self.subTest(tolerance=tolerance):
                with self.assertRaises(ValueError):
                    Settings(tolerance=tolerance)
        self.assertEqual(Settings(tolerance=0).tolerance, 0)

    def test_durations_must_be_positive_finite_numbers(self):
        names = ("silence_timeout", "release_duration", "lockout_duration", "max_capture_duration")
        for name in names:
            for value in (0, -1, math.nan, math.inf, -math.inf, 10**400, True, "5", None):
                with self.subTest(name=name, value=value):
                    with self.assertRaises(ValueError):
                        Settings(**{name: value})

    def test_counts_must_be_integers_with_meaningful_minimums(self):
        for value in (0, -1, 1.5, True, "3", None):
            with self.subTest(field="failed_attempt_limit", value=value):
                with self.assertRaises(ValueError):
                    Settings(failed_attempt_limit=value)
        for value in (0, 1, 2, -1, 4.5, True, "12", None):
            with self.subTest(field="max_knocks", value=value):
                with self.assertRaises(ValueError):
                    Settings(max_knocks=value)

    def test_reference_knock_count_must_fit_capture_buffer(self):
        with self.assertRaisesRegex(ValueError, "max_knocks"):
            Settings(max_knocks=3)
        self.assertEqual(Settings(max_knocks=4).max_knocks, 4)

    def test_reference_gaps_must_finish_before_silence_timeout(self):
        for gap in (1.5, 2.0):
            with self.subTest(gap=gap):
                with self.assertRaisesRegex(ValueError, "silence_timeout"):
                    Settings(reference_intervals=(0.25, gap, 0.25))

    def test_capture_limit_must_include_reference_and_trailing_silence(self):
        for limit in (2.0, 2.5):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError, "max_capture_duration"):
                    Settings(reference_intervals=(0.25, 0.5, 0.25), max_capture_duration=limit)
        Settings(reference_intervals=(0.25, 0.5, 0.25), max_capture_duration=2.501)


if __name__ == "__main__":
    unittest.main()
