"""Grids of analysis choices and the judgement of a law at each point of a grid.

A law holds at a point when, for each of its judged checks, every true
subject passes the check and no control passes it (``holds``). A check can
also list tracked subjects: their verdicts are recorded, not judged. They are
the strict expected failures of ``expectations.py``, or the subjects of a
check that the control passes too. Pass/fail thresholds are not part of a
grid: they stay at the values the law tests use.

A check sees only the axes it names, and it is judged once for each
combination of their values.

A measure that cannot be computed (for example the logarithm of a ratio with
a zero) makes the verdict on that subject *not computable* (``None``); the
values that could be computed are still recorded. Verdicts are combined so
that a certain failure is never hidden: ``False`` when a part is ``False``,
otherwise ``None`` when a part is ``None``.
"""

from __future__ import annotations

import json
import math
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Any

from conftest import SEEDS
from expectations import CONTROL, PREDICTS, SUBJECTS, expectation

# Sets of ten subject seeds; the first is the one the law tests use.
SEED_SETS = {
    f"{s[0]}-{s[-1]}": s for s in (SEEDS, tuple(range(10, 20)), tuple(range(20, 30)))
}

Point = Mapping[str, Any]
# What identifies a run of a subject, for example (seed, sessions).
RunKey = tuple[Any, ...]
# (subject, *run key) -> the record of one run.
Source = Callable[..., Any]


@dataclass(frozen=True)
class Axis:
    """One analysis choice; ``current`` is the value the law tests use."""

    name: str
    values: tuple[Any, ...]
    current: Any

    def __post_init__(self) -> None:
        if self.current not in self.values:
            raise ValueError(f"axis {self.name}: current {self.current!r} not in {self.values!r}")


@dataclass(frozen=True)
class Check:
    """One check of a law.

    ``axes`` names the axes that can change the check. ``runs`` lists the
    runs of a subject that a point needs, ``measure`` turns them into values
    (``None``: not computable), ``verdict`` is the law test's own judgement
    of the values, and ``margin`` is the distance from the values to the
    nearest threshold (negative: failed).
    """

    axes: tuple[str, ...]
    label: str
    true: tuple[str, ...]
    tracked: tuple[str, ...]
    controls: tuple[str, ...]
    runs: Callable[[str, Point], Sequence[RunKey]]
    measure: Callable[[Sequence[Any], Point], Sequence[Any]]
    verdict: Callable[[Sequence[Any], Point], tuple[bool, str]]
    margin: Callable[[Sequence[Any], Point], float]

    def __post_init__(self) -> None:
        if self.true and not self.controls:
            raise ValueError("a judged check needs a control")

    @property
    def subjects(self) -> tuple[str, ...]:
        return (*self.true, *self.tracked, *self.controls)


def roles(law: str, check: str) -> dict[str, tuple[str, ...]]:
    """True, tracked and control subjects of a check from ``expectations.py``."""
    by_status = {
        status: [s for s in SUBJECTS if expectation(law, s).status == status]
        for status in (PREDICTS, CONTROL)
    }
    tracked = [s for s in by_status[PREDICTS] if check in expectation(law, s).xfail]
    return {
        "true": tuple(s for s in by_status[PREDICTS] if s not in tracked),
        "tracked": tuple(tracked),
        "controls": tuple(by_status[CONTROL]),
    }


@dataclass(frozen=True)
class Law:
    """A grid for one law."""

    name: str
    axes: tuple[Axis, ...]
    checks: Mapping[str, Check]

    def __post_init__(self) -> None:
        names = {a.name for a in self.axes}
        for name, check in self.checks.items():
            if not set(check.axes) <= names:
                raise ValueError(f"check {name}: unknown axes {set(check.axes) - names}")
        if not any(c.true for c in self.checks.values()):
            raise ValueError(f"law {self.name}: no judged check")

    def points(self) -> list[Point]:
        names = [a.name for a in self.axes]
        return [dict(zip(names, v)) for v in product(*(a.values for a in self.axes))]

    def current_point(self) -> Point:
        return {a.name: a.current for a in self.axes}

    def effective_key(self, check: str, point: Point) -> RunKey:
        """The part of a point the check depends on."""
        return tuple(point[name] for name in self.checks[check].axes)

    def judged_key(self, point: Point) -> RunKey:
        """The part of a point the judgement of the law depends on."""
        judged = {name for check in self.checks.values() if check.true for name in check.axes}
        return tuple(point[a.name] for a in self.axes if a.name in judged)


def rounded(value: Any) -> Any:
    """Floats to six decimals; those JSON has no number for as ``"inf"``, ``"-inf"``, ``"nan"``."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, (list, tuple)):
        return [rounded(v) for v in value]
    return round(value, 6) if isinstance(value, float) else value


def judge_subject(check: Check, subject: str, point: Point, source: Source) -> dict:
    runs = [source(subject, *key) for key in check.runs(subject, point)]
    values = list(check.measure(runs, point))
    row: dict[str, Any] = {
        "ok": None,
        "not_computable": sum(v is None for v in values),
        "values": rounded(values),
    }
    if not values:
        raise ValueError(f"no values for {subject} at {point}")
    if row["not_computable"]:
        return row
    ok, detail = check.verdict(values, point)
    margin = rounded(float(check.margin(values, point)))
    return {**row, "ok": bool(ok), "detail": detail, "margin": margin}


def all_of(values: Sequence[bool | None]) -> bool | None:
    """``False`` if a part is ``False``, else ``None`` if a part is ``None``, else ``True``."""
    if any(v is False for v in values):
        return False
    return None if any(v is None for v in values) else True


def judge_check(check: Check, point: Point, source: Source) -> dict:
    subjects = {s: judge_subject(check, s, point, source) for s in check.subjects}
    if not check.true:
        return {"holds": None, "subjects": subjects}
    true_pass = all_of([subjects[s]["ok"] for s in check.true])
    passed = [subjects[s]["ok"] for s in check.controls]
    control_fail = all_of([None if ok is None else not ok for ok in passed])
    return {
        "true_pass": true_pass,
        "control_fail": control_fail,
        "holds": all_of([true_pass, control_fail]),
        "subjects": subjects,
    }


def evaluate(
    law: Law,
    points: Sequence[Point],
    source: Source,
    progress: Callable[[int], None] = lambda n: None,
) -> list[dict]:
    """Judge the law at each point; ``progress`` gets the number of points done."""
    rows: list[dict] = []
    done: dict[tuple[str, RunKey], dict] = {}
    for point in points:
        checks = {}
        for name, check in law.checks.items():
            key = (name, law.effective_key(name, point))
            if key not in done:
                done[key] = judge_check(check, {a: point[a] for a in check.axes}, source)
            checks[name] = done[key]
        judged = [checks[name]["holds"] for name, check in law.checks.items() if check.true]
        rows.append({"point": dict(point), "holds": all_of(judged), "checks": checks})
        progress(len(rows))
    return rows


def _tally(values: Sequence[bool | None], yes: str, no: str) -> dict[str, int]:
    return {
        "points": len(values),
        yes: sum(v is True for v in values),
        no: sum(v is False for v in values),
        "not_computable": sum(v is None for v in values),
    }


def summarize(law: Law, rows: Sequence[dict]) -> dict:
    """Counts per law, check and tracked subject.

    Each is counted over the points that differ in the axes it depends on.
    """
    checks, tracked = {}, {}
    for name, check in law.checks.items():
        distinct = {law.effective_key(name, r["point"]): r["checks"][name] for r in rows}.values()
        if check.true:
            checks[name] = _tally([c["holds"] for c in distinct], "held", "broken")
        if check.tracked:
            tracked[name] = {
                s: _tally([c["subjects"][s]["ok"] for c in distinct], "passed", "failed")
                for s in check.tracked
            }
    laws = {law.judged_key(r["point"]): r["holds"] for r in rows}.values()
    return {
        "law": _tally(list(laws), "held", "broken"),
        "checks": checks,
        "tracked": tracked,
    }


class RunStore:
    """Runs kept in a JSON Lines file, so an interrupted grid continues where it stopped.

    Runs are reused only when they are of the same ``law`` and were made by
    the same ``code`` (see ``multiverse.code_fingerprint``). One process at a
    time may write to a file.
    """

    def __init__(
        self,
        path: Path | None,
        law: str,
        code: str,
        source: Source,
        encode: Callable[[Any], Any],
        decode: Callable[[Any], Any],
    ) -> None:
        self._path = path
        self._law = law
        self._code = code
        self._source = source
        self._encode = encode
        self._runs: dict[RunKey, Any] = {}
        self._cut_at: int | None = None
        if path is not None and path.exists():
            for row in self._read(path):
                if (row["law"], row["code"]) == (law, code):
                    self._runs[tuple(row["key"])] = decode(row["run"])

    def _read(self, path: Path) -> list[dict]:
        data = path.read_bytes()
        end = data.rfind(b"\n") + 1
        if end < len(data):  # the writer was stopped in the middle of a line
            self._cut_at = end
        rows = []
        for n, line in enumerate(data[:end].splitlines(), 1):
            try:
                row = json.loads(line)
                rows.append({k: row[k] for k in ("law", "code", "key", "run")})
            except (ValueError, TypeError, KeyError) as e:
                raise ValueError(f"{path}:{n}: not a run record: {e!r}") from e
        return rows

    def _append(self, key: RunKey, run: Any) -> None:
        if self._cut_at is not None:
            os.truncate(self._path, self._cut_at)
            self._cut_at = None
        row = {"law": self._law, "code": self._code, "key": key, "run": self._encode(run)}
        with self._path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def __contains__(self, key: RunKey) -> bool:
        return tuple(key) in self._runs

    def put(self, key: RunKey, run: Any) -> None:
        """Keep a run made elsewhere (for example in another process)."""
        key = tuple(key)
        if key not in self._runs:
            if self._path is not None:
                self._append(key, run)
            self._runs[key] = run

    def __call__(self, *key: Any) -> Any:
        if key not in self._runs:
            self.put(key, self._source(*key))
        return self._runs[key]
