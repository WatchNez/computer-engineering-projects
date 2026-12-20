"""Behavioral integration tests for the hardware-independent controller."""

from copy import deepcopy
import math
import unittest

from knocklock.engine import KnockController, State
from knocklock.settings import Settings


class ControllerTests(unittest.TestCase):
    def setUp(self):
        # Binary-exact times make deadline boundary assertions unambiguous.
        self.settings = Settings(reference_intervals=(0.25, 0.5, 0.25))
        self.controller = KnockController(self.settings)

    def record(self, start=0.0, intervals=(0.25, 0.5, 0.25), controller=None):
        controller = controller or self.controller
        now = start
        events = controller.on_knock(now)
        for interval in intervals:
            now += interval
            events += controller.on_knock(now)
        return now, events

    @staticmethod
    def kinds(events):
        return [event.kind for event in events]

    def test_silence_completes_valid_attempt_and_requests_one_release(self):
        last, events = self.record()
        self.assertEqual(self.controller.state, State.CAPTURING)
        self.assertNotIn("release_requested", self.kinds(events))
        self.assertEqual(self.controller.advance(last + 1.49), [])
        events = self.controller.advance(last + 1.5)
        self.assertEqual(self.controller.state, State.RELEASED)
        self.assertEqual(self.kinds(events).count("release_requested"), 1)
        self.assertIn("attempt_accepted", self.kinds(events))
        self.assertEqual(self.controller.advance(last + 1.5), [])

    def test_uniform_tempo_changes_are_accepted(self):
        for intervals in ((0.125, 0.25, 0.125), (0.5, 1.0, 0.5)):
            with self.subTest(intervals=intervals):
                controller = KnockController(self.settings)
                last, _ = self.record(intervals=intervals, controller=controller)
                events = controller.advance(last + 1.5)
                self.assertIn("attempt_accepted", self.kinds(events))

    def test_wrong_rhythm_with_correct_knock_count_is_rejected(self):
        last, _ = self.record(intervals=(0.25, 0.25, 0.5))
        events = self.controller.advance(last + 1.5)
        self.assertIn("attempt_rejected", self.kinds(events))
        self.assertNotIn("release_requested", self.kinds(events))
        self.assertEqual(self.controller.failed_attempts, 1)
        self.assertEqual(self.controller.state, State.ARMED)

    def test_short_and_extra_knock_sequences_reject_without_matching_error(self):
        for intervals in ((), (0.25,), (0.25, 0.5), (0.25, 0.5, 0.25, 0.25)):
            with self.subTest(intervals=intervals):
                controller = KnockController(self.settings)
                last, _ = self.record(intervals=intervals, controller=controller)
                events = controller.advance(last + 1.5)
                rejected = [event for event in events if event.kind == "attempt_rejected"]
                self.assertEqual(len(rejected), 1)
                self.assertEqual(rejected[0].data["reason"], "wrong knock count")

    def test_idle_time_alone_does_not_create_failed_attempt(self):
        self.assertEqual(self.controller.advance(1000), [])
        self.assertEqual(self.controller.state, State.ARMED)
        self.assertEqual(self.controller.failed_attempts, 0)
        self.assertIsNone(self.controller.next_deadline)

    def test_knock_at_silence_boundary_finishes_old_attempt_first(self):
        self.controller.on_knock(0)
        events = self.controller.on_knock(1.5)
        kinds = self.kinds(events)
        self.assertLess(kinds.index("attempt_rejected"), kinds.index("knock_recorded"))
        recorded = next(event for event in events if event.kind == "knock_recorded")
        self.assertEqual(recorded.data["count"], 1)
        self.assertEqual(self.controller.failed_attempts, 1)
        self.assertEqual(self.controller.state, State.CAPTURING)
        self.assertEqual(self.controller.next_deadline, 3.0)

    def test_knock_at_success_deadline_is_ignored_during_release(self):
        last, _ = self.record()
        events = self.controller.on_knock(last + 1.5)
        self.assertIn("attempt_accepted", self.kinds(events))
        self.assertNotIn("knock_recorded", self.kinds(events))
        self.assertEqual(events[-1].kind, "knock_ignored")
        self.assertEqual(events[-1].data["reason"], "released")

    def test_release_reset_at_exact_deadline_and_ignored_input_not_queued(self):
        last, _ = self.record()
        self.controller.advance(last + 1.5)
        self.assertEqual(self.controller.next_deadline, 7.5)
        events = self.controller.on_knock(3)
        self.assertEqual(self.kinds(events), ["knock_ignored"])
        self.assertEqual(self.controller.advance(7.499), [])
        events = self.controller.advance(7.5)
        self.assertEqual(self.kinds(events), ["reset_requested", "state_changed"])
        self.assertEqual(self.controller.state, State.ARMED)
        self.assertEqual(self.controller.advance(100), [])
        self.assertEqual(self.controller.failed_attempts, 0)

    def test_knock_at_release_end_starts_new_capture(self):
        last, _ = self.record()
        self.controller.advance(last + 1.5)
        events = self.controller.on_knock(7.5)
        self.assertEqual(self.kinds(events)[0], "reset_requested")
        self.assertEqual(self.kinds(events)[-1], "knock_recorded")
        self.assertEqual(self.controller.state, State.CAPTURING)

    def test_delayed_tick_gives_full_release_window_from_processing_time(self):
        self.record()
        events = self.controller.advance(100)
        release = next(event for event in events if event.kind == "release_requested")
        self.assertEqual(release.timestamp, 100)
        self.assertEqual(release.data["until"], 105)
        self.assertNotIn("reset_requested", self.kinds(events))
        self.assertEqual(self.controller.advance(104.999), [])
        self.assertIn("reset_requested", self.kinds(self.controller.advance(105)))

    def test_three_failures_lock_out_then_expire_without_input(self):
        for start in (0.0, 2.0, 4.0):
            self.controller.on_knock(start)
            events = self.controller.advance(start + 1.5)
        self.assertEqual(self.controller.failed_attempts, 3)
        self.assertEqual(self.controller.state, State.LOCKED_OUT)
        self.assertEqual(self.kinds(events).count("lockout_started"), 1)
        self.assertEqual(self.controller.next_deadline, 185.5)
        self.assertEqual(self.kinds(self.controller.on_knock(10)), ["knock_ignored"])
        self.assertEqual(self.controller.failed_attempts, 3)
        self.assertEqual(self.controller.advance(185.499), [])
        events = self.controller.advance(185.5)
        self.assertIn("lockout_ended", self.kinds(events))
        self.assertEqual(self.controller.state, State.ARMED)
        self.assertEqual(self.controller.failed_attempts, 0)
        self.assertEqual(self.controller.advance(200), [])

    def test_knock_at_lockout_expiry_starts_new_capture(self):
        controller = KnockController(Settings(
            reference_intervals=(0.25, 0.5, 0.25), failed_attempt_limit=1,
        ))
        controller.on_knock(0)
        controller.advance(1.5)
        events = controller.on_knock(181.5)
        kinds = self.kinds(events)
        self.assertLess(kinds.index("lockout_ended"), kinds.index("knock_recorded"))
        self.assertEqual(controller.failed_attempts, 0)
        self.assertEqual(controller.state, State.CAPTURING)

    def test_success_resets_failure_streak(self):
        for start in (0.0, 2.0):
            self.controller.on_knock(start)
            self.controller.advance(start + 1.5)
        self.assertEqual(self.controller.failed_attempts, 2)
        last, _ = self.record(start=4)
        self.controller.advance(last + 1.5)
        self.assertEqual(self.controller.failed_attempts, 0)
        self.controller.advance(last + 6.5)
        self.controller.on_knock(last + 7)
        events = self.controller.advance(last + 8.5)
        self.assertEqual(self.controller.failed_attempts, 1)
        self.assertNotIn("lockout_started", self.kinds(events))

    def test_overflow_is_bounded_and_counts_as_one_failed_attempt(self):
        controller = KnockController(Settings(
            reference_intervals=(0.25, 0.5, 0.25), max_knocks=4,
        ))
        events = []
        for index in range(20):
            events += controller.on_knock(index / 8)
        self.assertEqual(self.kinds(events).count("knock_recorded"), 4)
        self.assertEqual(controller.failed_attempts, 0)
        self.assertLessEqual(len(controller._knocks), 4)
        events = controller.advance(19 / 8 + 1.5)
        rejected = [event for event in events if event.kind == "attempt_rejected"]
        self.assertEqual(len(rejected), 1)
        self.assertEqual(rejected[0].data["reason"], "too many knocks")
        self.assertEqual(controller.failed_attempts, 1)

    def test_continuous_input_hits_capture_deadline_without_silence(self):
        controller = KnockController(Settings(
            reference_intervals=(0.25, 0.5, 0.25), max_capture_duration=3.0,
        ))
        for now in (0, 0.5, 1.0, 1.5, 2.0, 2.5):
            controller.on_knock(now)
        self.assertEqual(controller.advance(2.999), [])
        events = controller.advance(3.0)
        rejected = next(event for event in events if event.kind == "attempt_rejected")
        self.assertEqual(rejected.data["reason"], "maximum capture duration exceeded")
        self.assertEqual(controller.state, State.ARMED)

    def test_late_tick_uses_earlier_deadline_when_deciding_capture_result(self):
        # Silence ended before the capture limit. A delayed tick may still accept.
        self.record()
        self.assertIn("attempt_accepted", self.kinds(self.controller.advance(100)))
        # The capture limit ended first. Delayed processing must not accept.
        controller = KnockController(Settings(
            reference_intervals=(0.25, 0.5, 0.25), max_capture_duration=3.0,
        ))
        self.record(intervals=(0.625, 1.25, 0.625), controller=controller)
        events = controller.advance(100)
        rejected = next(event for event in events if event.kind == "attempt_rejected")
        self.assertEqual(rejected.data["reason"], "maximum capture duration exceeded")
        self.assertNotIn("release_requested", self.kinds(events))

    def test_duplicate_timestamp_does_not_add_knock_or_move_timeout(self):
        self.controller.on_knock(0)
        events = self.controller.on_knock(0)
        self.assertEqual(self.kinds(events), ["knock_ignored"])
        self.assertEqual(events[0].data["reason"], "duplicate timestamp")
        self.assertEqual(self.controller.next_deadline, 1.5)
        self.controller.on_knock(0.25)
        self.controller.on_knock(0.75)
        self.controller.on_knock(1.0)
        self.assertIn("attempt_accepted", self.kinds(self.controller.advance(2.5)))

    def test_invalid_clock_input_never_mutates_controller(self):
        self.controller.on_knock(10)
        for timestamp in (-1, 9, math.nan, math.inf, -math.inf, 10**400, True, "11", None):
            for operation in (self.controller.advance, self.controller.on_knock):
                with self.subTest(timestamp=timestamp, operation=operation.__name__):
                    before = deepcopy(vars(self.controller))
                    with self.assertRaises(ValueError):
                        operation(timestamp)
                    self.assertEqual(vars(self.controller), before)


if __name__ == "__main__":
    unittest.main()
