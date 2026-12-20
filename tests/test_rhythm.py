"""Behavioral checks for the timing matcher, without any sensor hardware."""

import math
import unittest

from knocklock.rhythm import match_rhythm, normalize_intervals


class NormalizeIntervalsTests(unittest.TestCase):
    def test_returns_relative_timing(self):
        self.assertEqual(normalize_intervals([0.3, 0.6, 0.3]), (0.25, 0.5, 0.25))

    def test_accepts_a_generator(self):
        self.assertEqual(normalize_intervals(x for x in [1, 2, 1]), (0.25, 0.5, 0.25))

    def test_large_finite_intervals_do_not_overflow_sum(self):
        self.assertEqual(normalize_intervals([1e308, 1e308]), (0.5, 0.5))

    def test_rejects_invalid_measurements(self):
        invalid_cases = [
            None,
            [],
            [0.3],
            [0, 0.3],
            [-0.1, 0.3],
            [math.inf, 0.3],
            [-math.inf, 0.3],
            [math.nan, 0.3],
            [True, 0.3],
            ["0.3", 0.3],
            [None, 0.3],
            [1 + 2j, 0.3],
            [10**1000, 1],
            [5e-324, 1e308],
        ]
        for intervals in invalid_cases:
            with self.subTest(intervals=intervals):
                with self.assertRaises(ValueError):
                    normalize_intervals(intervals)


class MatchRhythmTests(unittest.TestCase):
    def test_accepts_same_rhythm_at_different_speeds(self):
        reference = [0.3, 0.6, 0.3]
        for speed_scale in (0.1, 0.5, 1, 2, 10):
            with self.subTest(speed_scale=speed_scale):
                result = match_rhythm(
                    [duration * speed_scale for duration in reference],
                    reference,
                    tolerance=0,
                )
                self.assertTrue(result.matched)
                self.assertAlmostEqual(result.worst_relative_error, 0)

    def test_rejects_changed_rhythm_with_same_count_and_duration(self):
        result = match_rhythm([0.6, 0.3, 0.3], [0.3, 0.6, 0.3])
        self.assertFalse(result.matched)
        self.assertAlmostEqual(result.worst_relative_error, 1)

    def test_rejects_wrong_knock_count(self):
        result = match_rhythm([0.3, 0.6], [0.3, 0.6, 0.3])
        self.assertFalse(result.matched)
        self.assertIsNone(result.worst_relative_error)
        self.assertIn("Expected 4 knocks", result.reason)
        self.assertIn("received 3", result.reason)

    def test_accepts_exact_tolerance_boundary(self):
        result = match_rhythm([0.25, 0.75], [0.5, 0.5], tolerance=0.5)
        self.assertTrue(result.matched)
        self.assertEqual(result.worst_relative_error, 0.5)

    def test_rejects_just_outside_tolerance(self):
        result = match_rhythm([0.24999, 0.75001], [0.5, 0.5], tolerance=0.5)
        self.assertFalse(result.matched)

    def test_one_bad_interval_cannot_be_hidden_by_averaging(self):
        result = match_rhythm([0.1, 0.3, 0.3, 0.3], [0.25] * 4, tolerance=0.25)
        self.assertFalse(result.matched)
        self.assertAlmostEqual(result.worst_relative_error, 0.6)

    def test_rejects_invalid_tolerance(self):
        for tolerance in (-0.1, 1, 2, math.inf, math.nan, True, "0.25", None):
            with self.subTest(tolerance=tolerance):
                with self.assertRaises(ValueError):
                    match_rhythm([1, 2], [1, 2], tolerance=tolerance)

    def test_rejects_invalid_reference_or_candidate(self):
        for candidate, reference in (([1], [1, 2]), ([1, 2], [1]), ([1, 0], [1, 2])):
            with self.subTest(candidate=candidate, reference=reference):
                with self.assertRaises(ValueError):
                    match_rhythm(candidate, reference)


if __name__ == "__main__":
    unittest.main()
