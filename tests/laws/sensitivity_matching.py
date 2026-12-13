"""The parameters of ``MatchingSubject`` screened for the generalized matching law (``test_matching.py``).

Factors and ranges (this tool's choice; none of the five values has a range
reported in the literature, and the docstrings of the model give no source
for its values):

- ``rate_hz``, ``learning_rate``, ``step_size``, ``floor``: half to twice
  the value the law test uses, levels evenly spaced on a log scale.
- ``stay``: 0 to 0.9, evenly spaced (0, 0.3, 0.6, 0.9). The law test uses
  0.5; the model's default is 0.

Not moved: the number of keys (the procedure has two), the first allocation,
the seeds (every point runs the law test's ten seeds), the procedure, the
analysis choices and the thresholds.

Outputs, per point over the ten seeds, with the functions of
``multiverse_matching.py`` at the analysis choices of the law test:

- ``M1``: margin of the sensitivity check, min over seeds of
  min(a − 0.83, 1.11 − a).
- ``M2``: margin of the deviation check, 0.10 − the largest
  |relative responses − relative reinforcers|.
- ``a_median``, ``a_min``, ``a_max``: the fitted sensitivities, so that a
  margin can be read as near the lower or the upper threshold.
"""

from __future__ import annotations

import inspect
from collections.abc import Sequence
from statistics import median
from typing import Any

import multiverse_matching
from conftest import SEEDS
from experiment_io.hw.backends.virtual import MatchingSubject
from multiverse import Entry
from multiverse_matching import Sessions, measure_deviation, measure_sensitivity
from sensitivity import Factor, Point
from test_matching import SESSIONS, run_sessions

FACTORS = (
    Factor("rate_hz", 0.5, 2.0, "log"),
    Factor("stay", 0.0, 0.9, "linear"),
    Factor("learning_rate", 0.0015, 0.006, "log"),
    Factor("step_size", 0.005, 0.02, "log"),
    Factor("floor", 0.01, 0.04, "log"),
)
# The values the law test uses (``test_matching.CARRIED``); the rest are the model's defaults.
CURRENT = {"rate_hz": 1.0, "stay": 0.5, "learning_rate": 0.003, "step_size": 0.01, "floor": 0.02}

OUTPUTS = {
    "M1": "margin of M1, min over seeds of min(a - 0.83, 1.11 - a); negative: failed",
    "M2": "margin of M2, 0.10 - the largest deviation over seeds and conditions; negative: failed",
    "a_median": "median over seeds of the sensitivity a",
    "a_min": "smallest sensitivity a over seeds",
    "a_max": "largest sensitivity a over seeds",
}

_ANALYSIS = multiverse_matching.LAW.current_point()
_CHECKS = multiverse_matching.LAW.checks


def run_key(point: Point, seed: int) -> tuple[Any, ...]:
    return (seed, *(point[f.name] for f in FACTORS))


def run(seed: int, *values: float) -> Sessions:
    """Counts per condition and session of one subject, as the law test runs it."""
    params = dict(zip((f.name for f in FACTORS), values))
    return run_sessions(lambda _: MatchingSubject(seed=seed, **params), carry=True, sessions=SESSIONS)


def outputs(runs: Sequence[Sessions]) -> dict[str, float | None]:
    a = measure_sensitivity(runs, _ANALYSIS)
    d = measure_deviation(runs, _ANALYSIS)
    a_ok = None not in a
    return {
        "M1": float(_CHECKS["M1"].margin(a, _ANALYSIS)) if a_ok else None,
        "M2": float(_CHECKS["M2"].margin(d, _ANALYSIS)) if None not in d else None,
        "a_median": median(a) if a_ok else None,
        "a_min": min(a) if a_ok else None,
        "a_max": max(a) if a_ok else None,
    }


ENTRY = Entry(
    multiverse_matching.LAW,
    run,
    multiverse_matching.encode,
    multiverse_matching.decode,
    ("conftest.py", "test_matching.py"),
    (inspect.getsource(run), repr(FACTORS)),
)
