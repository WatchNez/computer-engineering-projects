"""Validated settings loaded before the controller starts."""

from dataclasses import dataclass
import math
from numbers import Real

from .rhythm import normalize_intervals


def finite_number(name: str, value: object, *, positive: bool = True) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite number")
    try:
        number = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(number) or (number <= 0 if positive else number < 0):
        qualifier = "positive" if positive else "nonnegative"
        raise ValueError(f"{name} must be finite and {qualifier}")
    return number


@dataclass(frozen=True)
class Settings:
    # Four knocks with short / long / short gaps. Synthetic test input.
    reference_intervals: tuple[float, ...] = (0.2, 0.4, 0.2)
    tolerance: float = 0.25
    silence_timeout: float = 1.5
    release_duration: float = 5.0
    failed_attempt_limit: int = 3
    lockout_duration: float = 180.0
    max_knocks: int = 12
    max_capture_duration: float = 15.0

    def __post_init__(self) -> None:
        try:
            reference = tuple(self.reference_intervals)
        except TypeError as exc:
            raise ValueError("reference_intervals must be a sequence of numbers") from exc
        normalize_intervals(reference)
        object.__setattr__(self, "reference_intervals", reference)

        tolerance = finite_number("tolerance", self.tolerance, positive=False)
        if tolerance >= 1:
            raise ValueError("tolerance must be less than 1")
        for name in ("silence_timeout", "release_duration", "lockout_duration", "max_capture_duration"):
            finite_number(name, getattr(self, name))
        for name, minimum in (("failed_attempt_limit", 1), ("max_knocks", 3)):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
                raise ValueError(f"{name} must be an integer of at least {minimum}")

        if len(reference) + 1 > self.max_knocks:
            raise ValueError("the reference pattern exceeds max_knocks")
        if max(reference) >= self.silence_timeout:
            raise ValueError("each reference gap must be shorter than silence_timeout")
        if sum(reference) + self.silence_timeout >= self.max_capture_duration:
            raise ValueError("max_capture_duration must exceed reference duration plus silence_timeout")
