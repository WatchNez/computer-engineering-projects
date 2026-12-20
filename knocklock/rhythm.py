"""Compare knock rhythms independently of their overall speed.

Intervals are the elapsed seconds between consecutive, already-cleaned knock
events. Three knocks produce two intervals, the minimum supported rhythm.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from numbers import Real
from typing import Iterable


@dataclass(frozen=True)
class MatchResult:
    """The comparison result and values useful when tuning a prototype."""

    matched: bool
    reason: str
    reference_ratios: tuple[float, ...]
    candidate_ratios: tuple[float, ...]
    worst_relative_error: float | None


def _finite_real(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite number.")
    try:
        converted = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number.") from exc
    if not math.isfinite(converted):
        raise ValueError(f"{name} must be a finite number.")
    return converted


def normalize_intervals(intervals: Iterable[float]) -> tuple[float, ...]:
    """Return each interval as a fraction of the full rhythm duration.

    Require at least two positive finite real intervals. Booleans and strings
    are not timing measurements. Invalid data raises ``ValueError``. Extremely
    unequal intervals that cannot retain positive float ratios are rejected.
    """
    try:
        values = tuple(intervals)
    except TypeError as exc:
        raise ValueError("Intervals must be an iterable of timing measurements.") from exc
    if len(values) < 2:
        raise ValueError("A rhythm requires at least three knocks (two intervals).")

    durations = tuple(_finite_real(value, "Each interval") for value in values)
    if any(duration <= 0 for duration in durations):
        raise ValueError("Each interval must be greater than zero.")

    # Scale first so even a list of individually finite, very large intervals
    # can be normalized without overflowing their sum.
    largest = max(durations)
    scaled = tuple(duration / largest for duration in durations)
    total = math.fsum(scaled)
    ratios = tuple(duration / total for duration in scaled)
    if any(ratio <= 0 for ratio in ratios):
        raise ValueError("Interval range is too large to normalize reliably.")
    return ratios


def match_rhythm(
    candidate_intervals: Iterable[float],
    reference_intervals: Iterable[float],
    tolerance: float = 0.25,
) -> MatchResult:
    """Require the same knock count and match every normalized interval.

    ``tolerance=0.25`` permits each candidate ratio to differ from its
    corresponding reference ratio by at most 25% of that reference ratio.
    Each interval has to pass individually.
    A 1e-12 allowance handles floating-point rounding at the boundary.
    """
    allowed_error = _finite_real(tolerance, "Tolerance")
    if not 0 <= allowed_error < 1:
        raise ValueError("Tolerance must be at least zero and less than one.")

    reference = normalize_intervals(reference_intervals)
    candidate = normalize_intervals(candidate_intervals)
    if len(candidate) != len(reference):
        return MatchResult(
            matched=False,
            reason=(
                f"Expected {len(reference) + 1} knocks. "
                f"received {len(candidate) + 1}."
            ),
            reference_ratios=reference,
            candidate_ratios=candidate,
            worst_relative_error=None,
        )

    worst_error = max(
        abs(actual - expected) / expected
        for actual, expected in zip(candidate, reference)
    )
    matched = worst_error <= allowed_error + 1e-12
    reason = (
        "Rhythm matches."
        if matched
        else (
            f"Rhythm differs by up to {worst_error:.1%}. "
            f"allowed {allowed_error:.1%}."
        )
    )
    return MatchResult(
        matched=matched,
        reason=reason,
        reference_ratios=reference,
        candidate_ratios=candidate,
        worst_relative_error=worst_error,
    )
