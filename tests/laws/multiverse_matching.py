"""The grid of analysis choices for the generalized matching law (``test_matching.py``).

Axes (the value the law test uses is the ``current`` one):

- ``pooled``: how many of the last sessions are analyzed. Herrnstein (1961)
  pooled five; three and seven are this suite's choice on either side of it.
- ``sessions``: sessions per condition. Ten is the law test's value;
  Herrnstein's (1961) Table 1 reports 18 to 44.
- ``combining``: add the counts of the sessions and take one ratio, or take
  the ratio of each session and average (the log ratios for M1, the
  proportions for M2).
- ``fit``: least squares, or the median of the pairwise slopes (Theil-Sen).
- ``seeds``: three sets of ten subject seeds.

Not moved: the thresholds, the procedure (schedules, changeover delay,
reinforcers per session), the measure of behavior (response counts; the
thresholds were reported for them), the Fleshler-Hoffman seed, and the
subjects' parameters. The control has no memory, so its run has exactly
``pooled`` sessions.

A key without responses or reinforcers has no log ratio, and equal
reinforcer ratios in all conditions have no slope: the sensitivity is not
computable then. (``test_matching.measure`` would drop the condition and fit
the rest.)

References
----------
Herrnstein, R. J. (1961). Relative and absolute strength of response as a
    function of frequency of reinforcement. *Journal of the Experimental
    Analysis of Behavior*, *4*(3), 267–272.
    https://doi.org/10.1901/jeab.1961.4-267
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from itertools import combinations
from statistics import fmean, median

from conftest import SEEDS
from expectations import MATCHING
from multiverse_grid import Axis, Check, Law, Point, roles
from session_analyzer.analytics.matching import estimate_matching_parameters
from test_matching import (
    CARRIED,
    CHECK_LABELS,
    MAX_DEVIATION,
    POOLED,
    SENSITIVITY_HIGH,
    SENSITIVITY_LOW,
    SESSIONS,
    Condition,
    combine,
    judge_deviation,
    judge_sensitivity,
)

Sessions = Sequence[Sequence[Condition]]  # condition -> session -> counts

RATIO_OF_SUMS = "ratio of sums"
MEAN_OF_SESSIONS = "mean of sessions"
LEAST_SQUARES = "least squares"
THEIL_SEN = "Theil-Sen"
SEED_SETS = {
    f"{s[0]}-{s[-1]}": s for s in (SEEDS, tuple(range(10, 20)), tuple(range(20, 30)))
}


def ratios(sessions: Sessions, how: str) -> tuple[list[float], list[float]] | None:
    """Reinforcer and response ratios per condition; ``None`` when one has a zero."""
    x, y = [], []
    for rows in sessions:
        units = [combine(rows)] if how == RATIO_OF_SUMS else list(rows)
        if any(min(*u.responses, *u.reinforcers) == 0 for u in units):
            return None
        if how == RATIO_OF_SUMS:
            x.append(units[0].reinforcers[0] / units[0].reinforcers[1])
            y.append(units[0].responses[0] / units[0].responses[1])
        else:
            x.append(math.exp(fmean(math.log(u.reinforcers[0] / u.reinforcers[1]) for u in units)))
            y.append(math.exp(fmean(math.log(u.responses[0] / u.responses[1]) for u in units)))
    return x, y


def theil_sen(x: Sequence[float], y: Sequence[float]) -> float:
    """Median of the slopes of all pairs of points with different ``x`` (at least one pair)."""
    slopes = [
        (y[j] - y[i]) / (x[j] - x[i]) for i, j in combinations(range(len(x)), 2) if x[i] != x[j]
    ]
    return median(slopes)


def sensitivity(sessions: Sessions, how: str, fit: str) -> float | None:
    pair = ratios(sessions, how)
    if pair is None:
        return None
    x, y = pair
    if len(set(x)) < 2:
        return None
    if fit == LEAST_SQUARES:
        return estimate_matching_parameters(y, x).sensitivity
    return theil_sen([math.log(v) for v in x], [math.log(v) for v in y])


def deviations(sessions: Sessions, how: str) -> list[float | None]:
    """|relative responses − relative reinforcers| per condition."""
    out: list[float | None] = []
    for rows in sessions:
        units = [combine(rows)] if how == RATIO_OF_SUMS else list(rows)
        if any(sum(u.responses) == 0 or sum(u.reinforcers) == 0 for u in units):
            out.append(None)
        elif how == RATIO_OF_SUMS:
            out.append(units[0].deviation)
        else:
            out.append(
                abs(
                    fmean(u.responses[0] / sum(u.responses) for u in units)
                    - fmean(u.reinforcers[0] / sum(u.reinforcers) for u in units)
                )
            )
    return out


def last(run: Sessions, pooled: int) -> Sessions:
    return [rows[-pooled:] for rows in run]


def measure_sensitivity(runs: Sequence[Sessions], point: Point) -> list[float | None]:
    return [
        sensitivity(last(run, point["pooled"]), point["combining"], point["fit"]) for run in runs
    ]


def measure_deviation(runs: Sequence[Sessions], point: Point) -> list[float | None]:
    return [d for run in runs for d in deviations(last(run, point["pooled"]), point["combining"])]


def runs(subject: str, point: Point) -> list[tuple[int, int]]:
    sessions = point["sessions"] if subject in CARRIED else point["pooled"]
    return [(seed, sessions) for seed in SEED_SETS[point["seeds"]]]


def encode(run: Sessions) -> list:
    return [
        [
            [
                *c.responses,
                *c.reinforcers,
                c.shortest_post_changeover_s if c.post_changeover_reinforcers else None,
                c.post_changeover_reinforcers,
            ]
            for c in rows
        ]
        for rows in run
    ]


def decode(data: list) -> list[list[Condition]]:
    return [
        [
            Condition((b0, b1), (r0, r1), math.inf if gap is None else gap, n)
            for b0, b1, r0, r1, gap, n in rows
        ]
        for rows in data
    ]


LAW = Law(
    name=MATCHING,
    axes=(
        Axis("pooled", (3, 5, 7), POOLED),
        Axis("sessions", (10, 20, 30), SESSIONS),
        Axis("combining", (RATIO_OF_SUMS, MEAN_OF_SESSIONS), RATIO_OF_SUMS),
        Axis("fit", (LEAST_SQUARES, THEIL_SEN), LEAST_SQUARES),
        Axis("seeds", tuple(SEED_SETS), next(iter(SEED_SETS))),
    ),
    checks={
        "M1": Check(
            axes=("pooled", "sessions", "combining", "fit", "seeds"),
            label=CHECK_LABELS["M1"],
            **roles(MATCHING, "M1"),
            runs=runs,
            measure=measure_sensitivity,
            verdict=lambda v, point: judge_sensitivity(v),
            margin=lambda v, point: min(min(a - SENSITIVITY_LOW, SENSITIVITY_HIGH - a) for a in v),
        ),
        "M2": Check(
            axes=("pooled", "sessions", "combining", "seeds"),
            label=CHECK_LABELS["M2"],
            **roles(MATCHING, "M2"),
            runs=runs,
            measure=measure_deviation,
            verdict=lambda v, point: judge_deviation(v),
            margin=lambda v, point: MAX_DEVIATION - max(v),
        ),
    },
)
