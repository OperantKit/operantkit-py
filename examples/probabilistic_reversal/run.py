"""Probabilistic reversal learning with a virtual subject.

Two operanda are reinforced with probability .8 and .2, and the two
probabilities are exchanged after eight choices in a row of the richer one
(Bari et al., 2010; Dalton et al., 2016). Ten subjects each run eleven
sessions of 200 trials on the contingency-py ``ProbabilisticReversal``
schedule. The subject is the tabular Q-learner of contingency-py
(``contingency.envs.tabular``) with the learning and exploration rates used by
the law tests of this repository. It writes, next to this file:

- ``probabilistic_reversal.csv`` — the trials of one session (seed 0, last)
- ``probabilistic_reversal.png`` — that session, and the choices to criterion
  over successive reversals

and prints the measures of session-analyzer and, for six directions reported
for rats, in how many of the ten subjects the direction appears.
The subject's parameters were fixed before the first run and are not fitted.

Usage::

    python examples/probabilistic_reversal/run.py
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from statistics import fmean
from typing import Any

import gymnasium as gym
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from contingency.envs import ScheduleEnv  # noqa: E402
from contingency.envs.tabular import train_q  # noqa: E402
from contingency.schedules import ProbabilisticReversal  # noqa: E402
from session_analyzer.analytics import (  # noqa: E402
    analyze_reversals,
    analyze_win_stay_lose_shift,
)

OPERANDA = ("choice_0", "choice_1")
HIGH, LOW = 0.8, 0.2
CRITERION = 8
TRIALS = 200
SESSIONS = 11  # the mean number of training sessions in Dalton et al. (2016)
ITI_S = 15.0
SEEDS = tuple(range(10))
PASS_SEEDS = 9  # of 10: one-sided sign test, P(X >= 9 | n = 10, p = .5) = 11/1024

ALPHA = 0.1
EPSILON = 0.1
GAMMA = 0.0  # one state and one choice per trial: no later value to add


@dataclass
class Session:
    """One entry per trial."""

    choices: list[str] = field(default_factory=list)
    reinforced: list[bool] = field(default_factory=list)
    richer: list[str] = field(default_factory=list)


class TrialRecorder(gym.Wrapper[Any, Any, Any, Any]):
    """Record every trial and end the session after ``TRIALS`` of them."""

    def __init__(self, env: gym.Env[Any, Any]) -> None:
        super().__init__(env)
        self.sessions: list[Session] = []

    def reset(self, **kwargs: Any) -> tuple[Any, dict[str, Any]]:
        self.sessions.append(Session())
        return self.env.reset(**kwargs)

    def step(self, action: Any) -> tuple[Any, Any, bool, bool, dict[str, Any]]:
        obs, reward, terminated, truncated, info = self.env.step(action)
        session = self.sessions[-1]
        meta = info["outcome_meta"]
        # Each step falls on the start of a trial or later in it, so a choice
        # is reported on the step that made it. A step without a response
        # leaves the trial open.
        if "choice" in meta:
            session.choices.append(str(meta["choice"]))
            session.reinforced.append(bool(obs["last_sr"]))
            session.richer.append(str(meta["high_operandum"]))
        return obs, reward, terminated, truncated or len(session.choices) >= TRIALS, info


def run_subject(
    seed: int, *, high: float = HIGH, low: float = LOW, epsilon: float = EPSILON
) -> list[Session]:
    """Run ``SESSIONS`` sessions with one subject, whose values carry over."""

    def schedule(session_seed: int) -> ProbabilisticReversal:
        # Mixed with the subject's seed: train_q resets the environment with
        # 0, 1, 2, ... for every subject.
        mixed = np.random.SeedSequence([seed, session_seed]).generate_state(1)[0]
        return ProbabilisticReversal(
            iti=ITI_S,
            high_probability=high,
            low_probability=low,
            criterion=CRITERION,
            seed=int(mixed),
        )

    env = TrialRecorder(
        ScheduleEnv(schedule, operanda=OPERANDA, dt=ITI_S, max_time=10 * TRIALS * ITI_S)
    )
    train_q(
        env,
        episodes=SESSIONS,
        seed=seed,
        state=lambda obs: (),
        n_states=(),
        alpha=ALPHA,
        gamma=GAMMA,
        epsilon=epsilon,
    )
    return env.sessions


def choices_to_criterion(session: Session) -> list[int]:
    """Choices made in each phase that a reversal ended, the last eight included."""
    phases = analyze_reversals(session.choices, session.richer).phases
    return [p.n_correct + p.n_errors for p in phases if p.completed]


def _proportions(sessions: Sequence[Session], previous_choice: Any = "all") -> tuple[float, float]:
    """Win-stay and lose-shift over all sessions of a subject."""
    parts = [
        # The last trial of a session has no next choice and is left out, so
        # 1 - lose-shift is the proportion of stays without a reinforcer.
        analyze_win_stay_lose_shift(
            s.choices,
            s.reinforced,
            s.richer,
            previous_choice=previous_choice,
            no_next_choice="drop",
        )
        for s in sessions
    ]
    return (
        sum(p.n_win_stay for p in parts) / sum(p.n_win for p in parts),
        sum(p.n_lose_shift for p in parts) / sum(p.n_lose for p in parts),
    )


def _reversals(sessions: Sequence[Session]) -> list[int]:
    return [analyze_reversals(s.choices, s.richer).n_reversals for s in sessions]


def _perseverative(sessions: Sequence[Session]) -> tuple[float, float]:
    """Mean perseverative errors after the first reversal of a session and after later ones.

    Only sessions with both are used, and a phase that the session ended
    before the first correct choice is left out.
    """
    first, later = [], []
    for s in sessions:
        phases = analyze_reversals(s.choices, s.richer).phases[1:]
        errors = [p.perseverative_errors or 0 for p in phases if p.n_correct > 0]
        if len(errors) >= 2:
            first.append(errors[0])
            later.append(fmean(errors[1:]))
    return (fmean(first), fmean(later)) if first else (float("nan"), float("nan"))


Pair = tuple[float, float]


def _pairs(sessions: Sequence[Session], certain: Sequence[Session]) -> dict[str, Pair]:
    """The two values of each comparison; the direction holds when the first is larger."""
    win_stay, lose_shift = _proportions(sessions)
    win_stay_correct, lose_shift_correct = _proportions(sessions, "correct")
    win_stay_incorrect, lose_shift_incorrect = _proportions(sessions, "incorrect")
    reversals = _reversals(sessions)
    return {
        "stay_after_reinforcer": (win_stay, 1.0 - lose_shift),
        "win_stay_correct_over_incorrect": (win_stay_correct, win_stay_incorrect),
        "lose_shift_incorrect_over_correct": (lose_shift_incorrect, lose_shift_correct),
        "more_reversals_when_certain": (fmean(_reversals(certain)), fmean(reversals)),
        "fewer_perseverative_errors_later": _perseverative(sessions),
        "more_reversals_in_later_sessions": (fmean(reversals[-5:]), fmean(reversals[:5])),
    }


def _count(pairs: Sequence[Pair], test: Callable[[float, float], bool]) -> int:
    return sum(1 for a, b in pairs if test(a, b))


def _describe(subjects: Sequence[Sequence[Session]]) -> dict[str, float]:
    proportions = [_proportions(s) for s in subjects]
    return {
        "reversals_per_session": round(fmean(fmean(_reversals(s)) for s in subjects), 2),
        "win_stay": round(fmean(w for w, _ in proportions), 3),
        "lose_shift": round(fmean(ls for _, ls in proportions), 3),
    }


def _by_phase(subjects: Sequence[Sequence[Session]]) -> list[dict[str, float]]:
    """Mean choices to criterion for the initial discrimination and each reversal."""
    runs = [choices_to_criterion(s) for sessions in subjects for s in sessions]
    rows = []
    for k in range(max(map(len, runs))):
        values = [r[k] for r in runs if len(r) > k]
        rows.append({"phase": k, "sessions": len(values), "mean": round(fmean(values), 1)})
    return rows


def run_experiment() -> tuple[dict[str, Any], Session]:
    """Run all subjects; return the report and the session that is written out."""
    learners = [run_subject(seed) for seed in SEEDS]
    certain = [run_subject(seed, high=1.0, low=0.0) for seed in SEEDS]
    random = [run_subject(seed, epsilon=1.0) for seed in SEEDS]
    random_certain = [run_subject(seed, high=1.0, low=0.0, epsilon=1.0) for seed in SEEDS]

    pairs = [_pairs(s, c) for s, c in zip(learners, certain, strict=True)]
    random_pairs = [_pairs(s, c) for s, c in zip(random, random_certain, strict=True)]
    comparisons = {}
    for name in pairs[0]:
        values = [p[name] for p in pairs]
        larger = _count(values, lambda a, b: a > b)
        random_larger = _count([p[name] for p in random_pairs], lambda a, b: a > b)
        comparisons[name] = {
            "means": [round(fmean(v[i] for v in values), 3) for i in (0, 1)],
            "seeds_in_direction": larger,
            "seeds_opposite": _count(values, lambda a, b: a < b),
            "holds": larger >= PASS_SEEDS,
            "random_seeds_in_direction": random_larger,
            "random_holds": random_larger >= PASS_SEEDS,
        }
    report = {
        "learner": _describe(learners),
        "random": _describe(random),
        "choices_to_criterion": _by_phase(learners),
        "comparisons": comparisons,
    }
    return report, learners[0][-1]


def table_rows(report: dict[str, Any]) -> list[str]:
    """The numeric cells of the README tables, one string per row."""
    rows = [
        f"| {d['reversals_per_session']:.2f} | {d['win_stay']:.3f} | {d['lose_shift']:.3f} |"
        for d in (report["learner"], report["random"])
    ]
    rows += [
        f"| {r['phase']} | {r['mean']:.1f} | {r['sessions']} |"
        for r in report["choices_to_criterion"]
    ]
    rows += [
        f"| {c['means'][0]:.3f} | {c['means'][1]:.3f} | {c['seeds_in_direction']} "
        f"| {c['seeds_opposite']} | {c['random_seeds_in_direction']} |"
        for c in report["comparisons"].values()
    ]
    return rows


def write_csv(session: Session, path: Path) -> Path:
    lines = ["trial,choice,reinforced,richer_side"]
    trials = zip(session.choices, session.reinforced, session.richer, strict=True)
    lines += [f"{i},{c},{int(r)},{side}" for i, (c, r, side) in enumerate(trials, start=1)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def plot(session: Session, by_phase: Sequence[dict[str, float]], path: Path) -> Path:
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 6))
    trials = range(1, len(session.choices) + 1)
    side = [OPERANDA.index(s) for s in session.richer]
    top.step(trials, side, where="mid", color="0.6", label="richer side")
    for reinforced, color in ((True, "black"), (False, "tab:red")):
        points = [
            (t, OPERANDA.index(c))
            for t, c, r in zip(trials, session.choices, session.reinforced, strict=True)
            if r == reinforced
        ]
        label = "choice, reinforced" if reinforced else "choice, not reinforced"
        offset = 0.06 if reinforced else -0.06
        top.scatter(
            [t for t, _ in points],
            [c + offset for _, c in points],
            marker="|",
            color=color,
            label=label,
        )
    top.set_yticks([0, 1], OPERANDA)
    top.set_ylim(-0.3, 1.7)
    top.set_xlabel("Trial")
    top.set_title("Last session of the subject with seed 0", fontsize=10)
    top.legend(loc="upper center", ncol=3, fontsize=8)

    bottom.plot([r["phase"] for r in by_phase], [r["mean"] for r in by_phase], "o-", color="black")
    for r in by_phase:
        bottom.annotate(
            f"n={r['sessions']}",
            (r["phase"], r["mean"]),
            textcoords="offset points",
            xytext=(0, 7),
            ha="center",
            fontsize=8,
        )
    bottom.set_xticks([r["phase"] for r in by_phase])
    bottom.set_ylim(0, 1.2 * max(r["mean"] for r in by_phase))
    bottom.set_xlabel("Phase of the session (0 = initial discrimination, 1 = first reversal, ...)")
    bottom.set_ylabel("Choices to criterion")
    fig.tight_layout()
    fig.savefig(path, dpi=100, metadata={"Software": None})
    plt.close(fig)
    return path


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    report, session = run_experiment()
    csv = write_csv(session, args.out_dir / "probabilistic_reversal.csv")
    png = plot(session, report["choices_to_criterion"], args.out_dir / "probabilistic_reversal.png")
    print(json.dumps({"csv": str(csv), "png": str(png), **report}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
