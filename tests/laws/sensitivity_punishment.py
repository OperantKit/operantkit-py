"""The parameters of the Q-learning subject screened for punishment intensity (P1 of ``test_aversive_control.py``).

Factors and ranges (this tool's choice; none of the values has a range
reported in the literature, and the law test uses the defaults of
``contingency.envs.tabular.train_q`` and 100 training sessions without a
source):

- ``alpha`` (learning rate) and ``epsilon`` (exploration): half to twice the
  default, levels evenly spaced on a log scale.
- ``one_minus_gamma``: 1 − the discount factor, half to twice its default
  (gamma 0.9 to 0.975), log scale.
- ``episodes``: training sessions, half to twice the law test's 100, log
  scale, rounded to whole numbers (50, 79, 126, 200).

Not moved: the state bins of the learner (a function, not a number), the
punisher sizes, the schedule, the seeds (every point trains and evaluates the
law test's ten seeds, evaluation seed 1000 + training seed) and the
thresholds. Avoidance (A1) is a strict expected failure of the learner and is
not screened.

Outputs, per point over the ten seeds:

- ``P1``: a margin whose sign is the judgement of P1 (negative or zero:
  failed): over the steps from one punisher size to the next, the smallest of
  (a) the second smallest seed-paired drop of the suppression ratio, positive
  exactly when at least nine of the ten seeds drop, and (b) the drop of the
  median. When two medians are equal the judgement passes and this margin is
  zero. Unlike (b), the margin of ``multiverse_aversive_control.py`` counts
  seeds and takes few values.
- ``P1_seeds``: that margin of ``multiverse_aversive_control.py``.
- ``median_<size>``: median suppression ratio at each punisher size.
"""

from __future__ import annotations

import inspect
import math
from collections.abc import Sequence
from statistics import median
from typing import Any

import multiverse_aversive_control
from conftest import SEEDS
from contingency.envs.presets import make_punished_vi_env
from contingency.envs.tabular import FI_N_STATES, fi_state, train_q
from multiverse import Entry
from multiverse_aversive_control import by_level, margin_suppression
from sensitivity import Factor, Point
from test_aversive_control import (
    EPISODES,
    EVAL_SEED_OFFSET,
    PASS_SEEDS,
    PUNISHMENTS,
    VI_MEAN_S,
    q_policy,
    suppression_ratio,
)
from test_aversive_control import run as run_session

FACTORS = (
    Factor("alpha", 0.05, 0.2, "log"),
    Factor("one_minus_gamma", 0.025, 0.1, "log"),
    Factor("epsilon", 0.05, 0.2, "log"),
    Factor("episodes", EPISODES / 2, EPISODES * 2, "log"),
)
CURRENT = {"alpha": 0.1, "one_minus_gamma": 0.05, "epsilon": 0.1, "episodes": EPISODES}
TRAJECTORIES = 10
INTEGER = ("episodes",)  # rounded to a whole number before the run
JUDGED = ("P1",)

OUTPUTS = {
    "P1": "margin of P1, smallest over steps of min(2nd smallest seed-paired drop,"
    " drop of the median); negative or zero: failed",
    "P1_seeds": "margin of P1 of multiverse_aversive_control.py (seeds above nine)",
    **{f"median_{p}": f"median suppression ratio at punisher size {p}" for p in PUNISHMENTS},
}

Run = tuple[float, ...] | None


def as_arguments(
    alpha: float, one_minus_gamma: float, epsilon: float, episodes: float
) -> dict[str, Any]:
    """Arguments of ``train_q`` of a point; the number of sessions is a whole number."""
    return {
        "alpha": alpha,
        "gamma": 1.0 - one_minus_gamma,
        "epsilon": epsilon,
        "episodes": round(episodes),
    }


def run_key(point: Point, seed: int) -> tuple[Any, ...]:
    return (seed, *(point[f.name] for f in FACTORS))


def run(seed: int, *values: float) -> Run:
    """Suppression ratios of one seed, weakest punisher first; ``None`` if one is not computable."""
    args = as_arguments(*values)
    sessions = []
    for p in (0.0, *PUNISHMENTS):
        env = make_punished_vi_env(mean=VI_MEAN_S, punishment=p)
        q = train_q(env, seed=seed, state=fi_state, n_states=FI_N_STATES, **args)
        sessions.append(run_session(env, q_policy(q, fi_state), EVAL_SEED_OFFSET + seed))
    base, *punished = sessions
    ratios = tuple(suppression_ratio(base, s) for s in punished)
    return None if any(math.isnan(r) for r in ratios) else ratios


def encode(run: Run) -> list[float] | None:
    return None if run is None else list(run)


def decode(data: list[float] | None) -> Run:
    return None if data is None else tuple(data)


def continuous_margin(values: Sequence[Sequence[float]]) -> float:
    """Smallest over steps of min(the drop that ``PASS_SEEDS`` seeds exceed, drop of the median).

    ``values`` holds, per seed, the suppression ratios weakest punisher first.
    """
    out = math.inf
    for weak, strong in zip(by_level(values), by_level(values)[1:]):
        drops = sorted(w - s for w, s in zip(weak, strong, strict=True))
        out = min(out, drops[len(drops) - PASS_SEEDS], median(weak) - median(strong))
    return out


def outputs(runs: Sequence[Run]) -> dict[str, float | None]:
    if any(r is None for r in runs):
        return dict.fromkeys(OUTPUTS)
    values = [list(r) for r in runs if r is not None]
    medians = {f"median_{p}": median(v) for p, v in zip(PUNISHMENTS, by_level(values))}
    return {
        "P1": continuous_margin(values),
        "P1_seeds": float(margin_suppression(values, {})),
        **medians,
    }


ENTRY = Entry(
    multiverse_aversive_control.LAW,
    run,
    encode,
    decode,
    ("conftest.py", "test_aversive_control.py"),
    (inspect.getsource(run), inspect.getsource(as_arguments), repr(FACTORS)),
)

