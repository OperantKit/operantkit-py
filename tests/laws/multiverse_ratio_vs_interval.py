"""The grid of analysis choices for ratio versus yoked interval (``test_ratio_vs_interval.py``).

Axes (the value the law test uses is the ``current`` one):

- ``reinforcers``: reinforcers per session (V1, V2). The law test's sweep of
  the model's parameters covered 60 to 200. A longer session gives a subject
  that learns more history, so its values are equivalent only for a subject
  in steady state.
- ``yoked_seed_offset``: seed of the yoked subject minus that of its master
  (V1, V2).
- ``fh_seed``: seed of the Fleshler-Hoffman values of the VR.
- ``interpolation``: whether the convergence point is interpolated on the log
  of the reinforcement rate or on the rate (V3).
- ``seeds``: three sets of ten subject seeds.

Not moved: the thresholds, the ratios, the yoking, the exclusion of
reinforcer time from the rates, and the subjects' parameters.

Only V1 is judged. The control passes V2, which bounds the range of
reinforcement rates and does not discriminate; V3 is a strict expected
failure of every subject. Both are recorded. V3 runs the whole sweep of
ratios, with the law test's ``reinforcers`` and ``yoked_seed_offset``.
"""

from __future__ import annotations

from collections.abc import Sequence
from statistics import median

from conftest import FH_SEED, SEEDS
from expectations import RATIO_VS_INTERVAL
from multiverse_grid import SEED_SETS, Axis, Check, Law, Point, roles
from test_ratio_vs_interval import (
    CHECK_LABELS,
    CONVERGENCE_BAND,
    MAX_REINFORCERS_PER_HOUR,
    RATE_RATIO_MEDIAN,
    RATE_RATIO_MIN,
    RATIO,
    REINFORCERS,
    SUBJECTS,
    SWEEP_RATIOS,
    YOKED_SEED_OFFSET,
    convergence_point,
    judge_convergence,
    judge_rate_ratio,
    judge_reinforcement_range,
    run_pair,
    vr_dsl,
)

# Yoked VI reinforcers per hour and VR / yoked VI response rate of one pair.
Run = tuple[float, float]

LOG, LINEAR = "log", "linear"


def run(
    subject: str, seed: int, ratio: int, reinforcers: int, offset: int, fh_seed: int
) -> Run:
    """Run one pair."""
    make = SUBJECTS[subject](seed, ratio, offset)
    pair = run_pair(make, vr_dsl(ratio, fh_seed), reinforcers)
    for record in (pair.vr, pair.vi):
        if len(record.reinforcer_starts) != reinforcers:
            raise RuntimeError(
                f"{subject} seed {seed} VR {ratio}: "
                f"{len(record.reinforcer_starts)} of {reinforcers} reinforcers"
            )
    return pair.vi_reinforcers_per_hour, pair.rate_ratio


def encode(run: Run) -> list[float]:
    return list(run)


def decode(data: list[float]) -> Run:
    per_hour, ratio = data
    return per_hour, ratio


def pair_runs(subject: str, point: Point) -> list[tuple[int, ...]]:
    choices = (point["reinforcers"], point["yoked_seed_offset"], point["fh_seed"])
    return [(seed, RATIO, *choices) for seed in SEED_SETS[point["seeds"]]]


def sweep_runs(subject: str, point: Point) -> list[tuple[int, ...]]:
    return [
        (seed, ratio, REINFORCERS, YOKED_SEED_OFFSET, point["fh_seed"])
        for seed in SEED_SETS[point["seeds"]]
        for ratio in SWEEP_RATIOS
    ]


def measure_convergence(runs: Sequence[Run], point: Point) -> list[float]:
    n = len(SWEEP_RATIOS)
    return [
        convergence_point(runs[i : i + n], log_scale=point["interpolation"] == LOG)
        for i in range(0, len(runs), n)
    ]


def margin_convergence(v: Sequence[float], point: Point) -> float:
    low, high = CONVERGENCE_BAND
    return min(median(v) - low, high - median(v))


PAIR_AXES = ("reinforcers", "yoked_seed_offset", "fh_seed", "seeds")
V2_ROLES = roles(RATIO_VS_INTERVAL, "V2")

LAW = Law(
    name=RATIO_VS_INTERVAL,
    axes=(
        Axis("reinforcers", (60, 90, 120), REINFORCERS),
        Axis("yoked_seed_offset", (100, 200, 300), YOKED_SEED_OFFSET),
        Axis("fh_seed", (42, 43, 44), FH_SEED),
        Axis("interpolation", (LOG, LINEAR), LOG),
        Axis("seeds", tuple(SEED_SETS), f"{SEEDS[0]}-{SEEDS[-1]}"),
    ),
    checks={
        "V1": Check(
            axes=PAIR_AXES,
            label=CHECK_LABELS["V1"],
            **roles(RATIO_VS_INTERVAL, "V1"),
            runs=pair_runs,
            measure=lambda runs, point: [ratio for _, ratio in runs],
            verdict=lambda v, point: judge_rate_ratio(v),
            margin=lambda v, point: min(min(v) - RATE_RATIO_MIN, median(v) - RATE_RATIO_MEDIAN),
        ),
        "V2": Check(
            axes=PAIR_AXES,
            label=CHECK_LABELS["V2"],
            true=(),
            tracked=(*V2_ROLES["true"], *V2_ROLES["tracked"], *V2_ROLES["controls"]),
            controls=(),
            runs=pair_runs,
            measure=lambda runs, point: [per_hour for per_hour, _ in runs],
            verdict=lambda v, point: judge_reinforcement_range(v),
            margin=lambda v, point: MAX_REINFORCERS_PER_HOUR - max(v),
        ),
        "V3": Check(
            axes=("fh_seed", "interpolation", "seeds"),
            label=CHECK_LABELS["V3"],
            **roles(RATIO_VS_INTERVAL, "V3"),
            runs=sweep_runs,
            measure=measure_convergence,
            verdict=lambda v, point: judge_convergence(v),
            margin=margin_convergence,
        ),
    },
)
