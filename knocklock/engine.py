"""Process one virtual timeline of knocks and timer events.

Use on_knock(t) for a knock and advance(t) for a timer. Both methods
expect seconds on the same monotonic clock and return a list of events.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .rhythm import match_rhythm
from .settings import Settings, finite_number


class State(str, Enum):
    ARMED = "armed"
    CAPTURING = "capturing"
    RELEASED = "released"
    LOCKED_OUT = "locked_out"


@dataclass(frozen=True)
class Event:
    kind: str
    timestamp: float
    data: dict[str, Any] = field(default_factory=dict)


class KnockController:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings if settings is not None else Settings()
        self.state = State.ARMED
        self.failed_attempts = 0
        self._last_time: float | None = None
        self._knocks: list[float] = []
        self._last_knock: float | None = None
        self._overflow = False
        self._deadline: float | None = None

    @property
    def next_deadline(self) -> float | None:
        """When advance() next needs to run to process a timer."""
        if self.state == State.CAPTURING:
            assert self._last_knock is not None
            return min(
                self._last_knock + self.settings.silence_timeout,
                self._knocks[0] + self.settings.max_capture_duration,
            )
        return self._deadline

    def advance(self, timestamp: float) -> list[Event]:
        """Process expired timers. New windows start at processing time."""
        now = self._check_time(timestamp)
        events: list[Event] = []
        due = self.next_deadline
        if due is None or now < due:
            return events

        if self.state == State.CAPTURING:
            assert self._last_knock is not None
            capture_limit = self._knocks[0] + self.settings.max_capture_duration
            silence_end = self._last_knock + self.settings.silence_timeout
            # Judge which deadline occurred first, even when advance() is late.
            if capture_limit <= silence_end:
                self._reject(now, "maximum capture duration exceeded", events)
            elif self._overflow:
                self._reject(now, "too many knocks", events)
            else:
                self._finish_attempt(now, events)
        elif self.state == State.RELEASED:
            events.append(Event("reset_requested", now))
            self._deadline = None
            self._change_state(State.ARMED, now, events)
        elif self.state == State.LOCKED_OUT:
            self.failed_attempts = 0
            self._deadline = None
            events.append(Event("lockout_ended", now))
            self._change_state(State.ARMED, now, events)
        return events

    def on_knock(self, timestamp: float) -> list[Event]:
        """Process any elapsed timer before accepting a knock."""
        events = self.advance(timestamp)
        assert self._last_time is not None
        now = self._last_time
        if self.state in (State.RELEASED, State.LOCKED_OUT):
            events.append(Event("knock_ignored", now, {"reason": self.state.value}))
            return events

        if self.state == State.ARMED:
            self._knocks = [now]
            self._last_knock = now
            self._overflow = False
            self._change_state(State.CAPTURING, now, events)
            events.append(Event("knock_recorded", now, {"count": 1}))
        elif self._last_knock == now:
            events.append(Event("knock_ignored", now, {"reason": "duplicate timestamp"}))
        else:
            self._last_knock = now
            if len(self._knocks) < self.settings.max_knocks:
                self._knocks.append(now)
                events.append(Event("knock_recorded", now, {"count": len(self._knocks)}))
            else:
                self._overflow = True
                events.append(Event("knock_ignored", now, {"reason": "attempt exceeds max_knocks"}))
        return events

    def _finish_attempt(self, now: float, events: list[Event]) -> None:
        if len(self._knocks) != len(self.settings.reference_intervals) + 1:
            self._reject(now, "wrong knock count", events)
            return
        intervals = tuple(b - a for a, b in zip(self._knocks, self._knocks[1:]))
        result = match_rhythm(intervals, self.settings.reference_intervals, self.settings.tolerance)
        if not result.matched:
            self._reject(now, result.reason, events, intervals=intervals,
                         worst_relative_error=result.worst_relative_error)
            return
        self.failed_attempts = 0
        self._clear_capture()
        self._deadline = now + self.settings.release_duration
        events.append(Event("attempt_accepted", now, {
            "intervals": intervals,
            "ratios": result.candidate_ratios,
            "worst_relative_error": result.worst_relative_error,
        }))
        self._change_state(State.RELEASED, now, events)
        events.append(Event("release_requested", now, {
            "duration": self.settings.release_duration,
            "until": self._deadline,
        }))

    def _reject(self, now: float, reason: str, events: list[Event], **details: Any) -> None:
        self.failed_attempts += 1
        self._clear_capture()
        events.append(Event("attempt_rejected", now, {
            "reason": reason,
            "failed_attempts": self.failed_attempts,
            **details,
        }))
        if self.failed_attempts >= self.settings.failed_attempt_limit:
            self._deadline = now + self.settings.lockout_duration
            self._change_state(State.LOCKED_OUT, now, events)
            events.append(Event("lockout_started", now, {"until": self._deadline}))
        else:
            self._change_state(State.ARMED, now, events)

    def _clear_capture(self) -> None:
        self._knocks = []
        self._last_knock = None
        self._overflow = False

    def _change_state(self, new_state: State, now: float, events: list[Event]) -> None:
        previous = self.state
        self.state = new_state
        events.append(Event("state_changed", now, {"from": previous.value, "to": new_state.value}))

    def _check_time(self, timestamp: float) -> float:
        now = finite_number("timestamp", timestamp, positive=False)
        if self._last_time is not None and now < self._last_time:
            raise ValueError("timestamps must not go backwards. Use one monotonic clock")
        self._last_time = now
        return now
