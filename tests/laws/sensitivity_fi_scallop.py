"""The parameters of ``ScallopSubject`` screened for the fixed-interval scallop (``test_fi_scallop.py``).

Factors and ranges (this tool's choice; none of the values has a range
reported in the literature):

- ``max_rate_hz``: half to twice the value the law test uses, levels evenly
  spaced on a log scale.
- ``exponent``: half to twice, log scale. The law test's docstring says the
  value was chosen so that the checks pass (a square law keeps the index of
  curvature near its threshold).
- ``cv``: half to twice, log scale. A cv of 1 is drawn by another branch of
  the model (exponential intervals) and is not a level.

Not moved: ``ramp_s``, which the law test ties to the interval of the
schedule (the subject's rate reaches its top at the end of the interval);
the schedule; the seeds (every point runs the law test's ten seeds); the
analysis choices and the thresholds.

Outputs, per point over the ten seeds, with the functions of
``multiverse_fi_scallop.py`` at the analysis choices of the law test: the
margin of each check (distance to the threshold, min over seeds; negative:
failed). A margin is not computable when a measure of one seed is not.
"""

from __future__ import annotations

import inspect
from collections.abc import Sequence
from typing import Any

import multiverse_fi_scallop
from conftest import SEEDS, intervals
from experiment_io.hw.backends.virtual import ScallopSubject
from multiverse import Entry
from multiverse_fi_scallop import Run
from sensitivity import Factor, Point
from test_fi_scallop import (
    INTERVAL_S,
    SCALLOP_CV,
    SCALLOP_EXPONENT,
    SCALLOP_MAX_RATE_HZ,
    fi_record,
)

FACTORS = (
    Factor("max_rate_hz", 1.0, 4.0, "log"),
    Factor("exponent", 2.0, 8.0, "log"),
    Factor("cv", 0.15, 0.6, "log"),
)
CURRENT = {"max_rate_hz": SCALLOP_MAX_RATE_HZ, "exponent": SCALLOP_EXPONENT, "cv": SCALLOP_CV}
TRAJECTORIES = 10

_ANALYSIS = multiverse_fi_scallop.LAW.current_point()
_CHECKS = multiverse_fi_scallop.LAW.checks
JUDGED = tuple(_CHECKS)

OUTPUTS = {
    name: f"margin of {name}, min over seeds; negative: failed ({check.label})"
    for name, check in _CHECKS.items()
}


def run_key(point: Point, seed: int) -> tuple[Any, ...]:
    return (seed, *(point[f.name] for f in FACTORS))


def run(seed: int, *values: float) -> Run:
    """The inter-reinforcement intervals of one session, as the law test runs it."""
    params = dict(zip((f.name for f in FACTORS), values))
    record = fi_record(ScallopSubject(ramp_s=INTERVAL_S, seed=seed, **params))
    return tuple((onset, end, tuple(rs)) for onset, end, rs in intervals(record))


def outputs(runs: Sequence[Run]) -> dict[str, float | None]:
    out: dict[str, float | None] = {}
    for name, check in _CHECKS.items():
        v = check.measure(runs, _ANALYSIS)
        out[name] = None if None in v else float(check.margin(v, _ANALYSIS))
    return out


ENTRY = Entry(
    multiverse_fi_scallop.LAW,
    run,
    multiverse_fi_scallop.encode,
    multiverse_fi_scallop.decode,
    ("conftest.py", "test_fi_scallop.py"),
    (inspect.getsource(run), repr(FACTORS)),
)
