"""The grid of analysis choices for punishment and avoidance (``test_aversive_control.py``).

Axes (the value the law test uses is the ``current`` one):

- ``eval_seed_offset``: seed of the evaluation session minus the training seed.
- ``seeds``: three sets of ten training seeds.

Not moved: the thresholds, the procedure (punisher sizes, R-S intervals,
session length), the number of evaluation sessions (one, which the sign test
assumes), and the learner's parameters.

P1 is judged; A1, a strict expected failure of the learner, is recorded. The
learner is trained once and evaluated under every ``eval_seed_offset``: a run
is one trained subject at one level and holds one session per offset.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import astuple
from statistics import median

from conftest import SEEDS
from multiverse_grid import SEED_SETS, Axis, Check, Law, Point
from test_aversive_control import (
    EVAL_SEED_OFFSET,
    PASS_SEEDS,
    PUNISHMENTS,
    RS_LEVELS,
    Session,
    avoidance_policy,
    avoidance_rate,
    judge_avoidance,
    judge_order,
    judge_suppression,
    punished_policy,
    suppression_ratio,
)
from test_aversive_control import run as run_session

Run = tuple[Session, ...]

AVERSIVE_CONTROL = "aversive_control"
EVAL_OFFSETS = (1000, 2000, 3000)
P1_LEVELS = (0.0, *PUNISHMENTS)
POLICIES = {"P1": punished_policy, "A1": avoidance_policy}
CHECK_LABELS = {
    "P1": "suppression grows with punisher size in ≥ 9 of 10 seeds (Azrin, 1960)",
    "A1": "rate falls as the R-S interval lengthens in ≥ 9 of 10 seeds (Sidman, 1953)",
}


def run(subject: str, check: str, level: float, seed: int) -> Run:
    """Train at one level, then one session per evaluation seed."""
    env, policy = POLICIES[check](subject, level, seed)
    return tuple(run_session(env, policy, offset + seed) for offset in EVAL_OFFSETS)


def encode(run: Run) -> list:
    return [list(astuple(session)) for session in run]


def decode(data: list) -> Run:
    return tuple(Session(*session) for session in data)


def level_runs(
    check: str, levels: Sequence[float]
) -> Callable[[str, Point], list[tuple[str, float, int]]]:
    return lambda subject, point: [
        (check, level, seed) for seed in SEED_SETS[point["seeds"]] for level in levels
    ]


def evaluated(runs: Sequence[Run], point: Point, n: int) -> list[list[Session]]:
    """Sessions at the point's evaluation seed: subject seed -> the ``n`` levels."""
    sessions = [run[EVAL_OFFSETS.index(point["eval_seed_offset"])] for run in runs]
    return [sessions[i : i + n] for i in range(0, len(sessions), n)]


def measure_suppression(runs: Sequence[Run], point: Point) -> list[list[float] | None]:
    """Suppression ratios per seed, weakest punisher first."""
    out: list[list[float] | None] = []
    for base, *punished in evaluated(runs, point, len(P1_LEVELS)):
        ratios = [suppression_ratio(base, s) for s in punished]
        out.append(None if any(math.isnan(r) for r in ratios) else ratios)
    return out


def measure_avoidance(runs: Sequence[Run], point: Point) -> list[list[float]]:
    """Response rates per seed, shortest R-S interval first."""
    return [[avoidance_rate(s) for s in row] for row in evaluated(runs, point, len(RS_LEVELS))]


def by_level(values: Sequence[Sequence[float]]) -> list[tuple[float, ...]]:
    return list(zip(*values, strict=True))


def margin_seeds(values: Sequence[Sequence[float]], point: Point) -> float:
    """Seeds above the required nine, at the step with the fewest."""
    return min(judge_order(by_level(values))[1]) - PASS_SEEDS


def margin_suppression(values: Sequence[Sequence[float]], point: Point) -> float:
    """As ``margin_seeds``; negative too when medians are out of order."""
    medians = [median(v) for v in by_level(values)]
    rise = max(b - a for a, b in zip(medians, medians[1:]))
    seeds = margin_seeds(values, point)
    return min(seeds, -rise) if rise > 0 else seeds


AXES = ("eval_seed_offset", "seeds")

LAW = Law(
    name=AVERSIVE_CONTROL,
    axes=(
        Axis("eval_seed_offset", EVAL_OFFSETS, EVAL_SEED_OFFSET),
        Axis("seeds", tuple(SEED_SETS), f"{SEEDS[0]}-{SEEDS[-1]}"),
    ),
    checks={
        "P1": Check(
            axes=AXES,
            label=CHECK_LABELS["P1"],
            true=("q",),
            tracked=(),
            controls=("random",),
            runs=level_runs("P1", P1_LEVELS),
            measure=measure_suppression,
            verdict=lambda v, point: judge_suppression(by_level(v)),
            margin=margin_suppression,
        ),
        "A1": Check(
            axes=AXES,
            label=CHECK_LABELS["A1"],
            true=(),
            tracked=("q",),
            controls=("random",),
            runs=level_runs("A1", RS_LEVELS),
            measure=measure_avoidance,
            verdict=lambda v, point: judge_avoidance(by_level(v)),
            margin=margin_seeds,
        ),
    },
)
