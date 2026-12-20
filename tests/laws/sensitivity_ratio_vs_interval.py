"""The parameters of ``IrtCopyistSubject`` screened for ratio versus yoked interval (``test_ratio_vs_interval.py``).

Factors and ranges (this tool's choice; none of the values has a range
reported in the literature):

- ``pool_size``: 5 to 200, levels evenly spaced on a log scale and rounded
  to whole numbers (5, 17, 58, 200). The law test's docstring says its value
  (70) was chosen from a sweep of 5 to 200.
- ``cv``: 0.1 to 0.5, log scale, the range the same docstring says was swept.
- ``initial_rate_hz``: half to twice the model's default (the law test uses
  the default), log scale.

Not moved: the yoking (the yoked subject starts from the master's pool), the
ratio, the number of reinforcers, the seeds (every point runs the law test's
ten pairs), the seed of the variable-ratio values and the thresholds.

Outputs, per point over the ten pairs, with the margins of
``multiverse_ratio_vs_interval.py`` (negative: failed):

- ``V1``: min(smallest rate ratio − 1.0, median rate ratio − 1.5); judged.
- ``V2``: 300 − the largest yoked reinforcers per hour; recorded (the
  control passes it).
- ``ratio_median``: median of the VR / yoked VI response-rate ratios.
"""

from __future__ import annotations

import inspect
from collections.abc import Sequence
from statistics import median
from typing import Any

import multiverse_ratio_vs_interval
from conftest import FH_SEED, SEEDS
from experiment_io.hw.backends.virtual import IrtCopyistSubject
from multiverse import Entry
from multiverse_ratio_vs_interval import Run
from sensitivity import Factor, Point
from test_ratio_vs_interval import CV, POOL_SIZE, RATIO, REINFORCERS, YOKED_SEED_OFFSET, run_pair, vr_dsl

FACTORS = (
    Factor("pool_size", 5.0, 200.0, "log"),
    Factor("cv", 0.1, 0.5, "log"),
    Factor("initial_rate_hz", 0.5, 2.0, "log"),
)
CURRENT = {"pool_size": POOL_SIZE, "cv": CV, "initial_rate_hz": 1.0}
TRAJECTORIES = 10
INTEGER = ("pool_size",)  # rounded to a whole number before the run
JUDGED = ("V1",)

OUTPUTS = {
    "V1": "margin of V1, min(smallest ratio - 1.0, median ratio - 1.5); negative: failed",
    "V2": "margin of V2, 300 - the largest yoked reinforcers per hour; recorded, not judged",
    "ratio_median": "median over pairs of the VR / yoked VI response-rate ratio",
}

_ANALYSIS = multiverse_ratio_vs_interval.LAW.current_point()
_CHECKS = multiverse_ratio_vs_interval.LAW.checks


def as_arguments(pool_size: float, cv: float, initial_rate_hz: float) -> dict[str, Any]:
    """Constructor arguments of a point; the pool size is a whole number."""
    return {"pool_size": round(pool_size), "cv": cv, "initial_rate_hz": initial_rate_hz}


def run_key(point: Point, seed: int) -> tuple[Any, ...]:
    return (seed, *(point[f.name] for f in FACTORS))


def run(seed: int, *values: float) -> Run:
    """One master and its yoked subject, as the law test runs them."""
    args = as_arguments(*values)
    pool = IrtCopyistSubject(seed=seed, **args).pool

    def make(yoked: bool) -> IrtCopyistSubject:
        return IrtCopyistSubject(
            pool_size=args["pool_size"],
            cv=args["cv"],
            initial_irts=pool,
            seed=seed + YOKED_SEED_OFFSET if yoked else seed,
        )

    pair = run_pair(make, vr_dsl(RATIO, FH_SEED), REINFORCERS)
    for record in (pair.vr, pair.vi):
        if len(record.reinforcer_starts) != REINFORCERS:
            raise RuntimeError(
                f"seed {seed} {args}: {len(record.reinforcer_starts)} of {REINFORCERS} reinforcers"
            )
    return pair.vi_reinforcers_per_hour, pair.rate_ratio


def outputs(runs: Sequence[Run]) -> dict[str, float | None]:
    ratios = [r for _, r in runs]
    return {
        "V1": float(_CHECKS["V1"].margin(ratios, _ANALYSIS)),
        "V2": float(_CHECKS["V2"].margin([h for h, _ in runs], _ANALYSIS)),
        "ratio_median": median(ratios),
    }


ENTRY = Entry(
    multiverse_ratio_vs_interval.LAW,
    run,
    multiverse_ratio_vs_interval.encode,
    multiverse_ratio_vs_interval.decode,
    ("conftest.py", "test_ratio_vs_interval.py"),
    (inspect.getsource(run), inspect.getsource(as_arguments), repr(FACTORS)),
)
