"""The grid of analysis choices for the fixed-interval scallop (``test_fi_scallop.py``).

Axes (the value the law test uses is the ``current`` one):

- ``min_responses``: intervals with fewer responses have no index of
  curvature (F3). Four and twelve are this suite's choice on either side of
  the law test's eight.
- ``grid``: steps of the breakpoint search (F1), a numerical precision.
- ``averaging``: median or mean of the intervals of a session (F1, F3).
- ``first_interval``: keep or drop the interval that starts with the session.
  With 29 intervals F4 asks for the same share of them (24 of 30).
- ``seeds``: three sets of ten subject seeds.

Not moved: the thresholds, the procedure, the number of segments (ten) and of
divisions (four; the thresholds were reported for them), and the subjects'
parameters.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from functools import cache
from statistics import fmean, median
from typing import Any

from conftest import (
    SEEDS,
    TwoState,
    fifth_to_first_ratio,
    increase_fraction,
    intervals,
)
from expectations import FI_SCALLOP
from multiverse_grid import SEED_SETS, Axis, Check, Law, Point, roles
from test_fi_scallop import (
    BREAKPOINT,
    BREAKPOINT_MARGIN,
    CHECK_LABELS,
    CRITERIA,
    CURVATURE,
    CURVATURE_MIN_RESPONSES,
    FIFTH_TO_FIRST,
    GRID,
    INCREASE_FRACTION,
    LATE_PEAK_INTERVALS,
    REINFORCERS,
    SUBJECTS,
    curvatures,
    fi_record,
    is_late_peak_count,
    judge,
    late_peaks,
    segments_of,
    two_state_fits,
)

Interval = tuple[float, float, tuple[float, ...]]
Run = tuple[Interval, ...]

AVERAGING: dict[str, Callable[[Sequence[float]], float]] = {"median": median, "mean": fmean}
KEPT, DROPPED = "kept", "dropped"


def run(subject: str, seed: int) -> Run:
    """The inter-reinforcement intervals of one session."""
    record = fi_record(SUBJECTS[subject](seed))
    return tuple((onset, end, tuple(rs)) for onset, end, rs in intervals(record))


def encode(run: Run) -> list:
    return [[onset, end, list(rs)] for onset, end, rs in run]


def decode(data: list) -> Run:
    return tuple((onset, end, tuple(rs)) for onset, end, rs in data)


@cache
def fit(interval: Interval, grid: int) -> TwoState | None:
    return next(iter(two_state_fits([interval], grid)), None)


def kept(run: Run, point: Point) -> Run:
    return run if point["first_interval"] == KEPT else run[1:]


def average(values: Sequence[float], point: Point) -> float | None:
    return AVERAGING[point["averaging"]](values) if values else None


def breakpoint_of(run: Run, point: Point) -> float | None:
    fits = [fit(iv, point["grid"]) for iv in kept(run, point)]
    return average([f.break_fraction for f in fits if f is not None], point)


def curvature_of(run: Run, point: Point) -> float | None:
    return average(curvatures(kept(run, point), point["min_responses"]), point)


def of_segments(value: Callable[[list[list[int]]], float]) -> Callable[[Run, Point], Any]:
    def of(run: Run, point: Point) -> float | None:
        try:
            return value(segments_of(kept(run, point)))
        except ZeroDivisionError:
            return None

    return of


def runs(subject: str, point: Point) -> list[tuple[int]]:
    return [(seed,) for seed in SEED_SETS[point["seeds"]]]


def n_intervals(point: Point) -> int:
    return REINFORCERS if point["first_interval"] == KEPT else REINFORCERS - 1


def check(
    name: str,
    axes: tuple[str, ...],
    value: Callable[[Run, Point], float | None],
    margin: Callable[[float], float],
) -> Check:
    ok = CRITERIA[name][1]
    return Check(
        axes=(*axes, "first_interval", "seeds"),
        label=CHECK_LABELS[name],
        **roles(FI_SCALLOP, name),
        runs=runs,
        measure=lambda runs, point: [value(run, point) for run in runs],
        verdict=lambda v, point: judge(v, ok),
        margin=lambda v, point: min(margin(x) for x in v),
    )


def late_peak_check() -> Check:
    """F4, whose criterion depends on how many intervals are kept."""
    return Check(
        axes=("first_interval", "seeds"),
        label=CHECK_LABELS["F4"],
        **roles(FI_SCALLOP, "F4"),
        runs=runs,
        measure=lambda runs, point: [of_segments(late_peaks)(run, point) for run in runs],
        verdict=lambda v, point: judge(v, lambda x: is_late_peak_count(x, n_intervals(point))),
        margin=lambda v, point: min(v) - LATE_PEAK_INTERVALS * n_intervals(point) / REINFORCERS,
    )


LAW = Law(
    name=FI_SCALLOP,
    axes=(
        Axis("min_responses", (4, 8, 12), CURVATURE_MIN_RESPONSES),
        Axis("grid", (100, 200, 400), GRID),
        Axis("averaging", tuple(AVERAGING), "median"),
        Axis("first_interval", (KEPT, DROPPED), KEPT),
        Axis("seeds", tuple(SEED_SETS), f"{SEEDS[0]}-{SEEDS[-1]}"),
    ),
    checks={
        "F1": check(
            "F1",
            ("grid", "averaging"),
            breakpoint_of,
            lambda x: BREAKPOINT_MARGIN - abs(x - BREAKPOINT),
        ),
        "F2": check("F2", (), of_segments(increase_fraction), lambda x: x - INCREASE_FRACTION),
        "F2aux": check(
            "F2aux", (), of_segments(fifth_to_first_ratio), lambda x: x - FIFTH_TO_FIRST
        ),
        "F3": check(
            "F3", ("min_responses", "averaging"), curvature_of, lambda x: x - CURVATURE
        ),
        "F4": late_peak_check(),
    },
)
