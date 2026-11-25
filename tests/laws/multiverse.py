"""Judge a law at every point of a grid of analysis choices.

Run from the package root with the test environment, one law at a time::

    .venv/bin/python tests/laws/multiverse.py --law matching --out matching.json

The law tests fix each analysis choice (how many sessions to pool, how to
fit, which seeds) at one value. This tool repeats their judgement, with the
same functions and the same thresholds, under every combination of
defensible values, after the multiverse analysis of Steegen et al. (2016).
Only choices that answer the same question are combined; choices that change
what is measured are left out (Del Giudice & Gangestad, 2021). The grids are
in ``multiverse_<law>.py``; the judgement is described in
``multiverse_grid.py``.

The result file (JSON) has one entry per point: the point, whether the law
holds there (``true``, ``false``, or ``null`` for not computable), and per
check and subject the verdict, every value and the margin to the threshold.
The margins are a record, not material for choosing thresholds.

``--runs FILE`` keeps every run in ``FILE`` as it finishes; a later call with
the same file continues from there. Runs made by other code (``code`` in the
result file is its hash) are not reused.

References
----------
Del Giudice, M., & Gangestad, S. W. (2021). A traveler's guide to the
    multiverse: Promises, pitfalls, and a framework for the evaluation of
    analytic decisions. *Advances in Methods and Practices in Psychological
    Science*, *4*(1). https://doi.org/10.1177/2515245920954925
Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing
    transparency through a multiverse analysis. *Perspectives on
    Psychological Science*, *11*(5), 702–712.
    https://doi.org/10.1177/1745691616658637
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import inspect
import json
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import multiverse_matching  # noqa: E402
import test_matching  # noqa: E402
from multiverse_grid import Law, RunStore, Source, evaluate, summarize  # noqa: E402

# Packages a run executes; the analysis is repeated each time and is not listed.
RUN_PACKAGES = (
    "contingency",
    "contingency_core",
    "contingency_dsl",
    "experiment_core",
    "experiment_io",
    "session_recorder",
    "session_runner",
)


@dataclass(frozen=True)
class Entry:
    """A law's grid, where its runs come from, and the suite files that define a run."""

    law: Law
    source: Source
    encode: Callable[[Any], Any]
    decode: Callable[[Any], Any]
    files: tuple[str, ...]


LAWS = {
    "matching": Entry(
        multiverse_matching.LAW,
        # Not the cached wrapper: the run store already keeps every run.
        test_matching.subject_sessions.__wrapped__,
        multiverse_matching.encode,
        multiverse_matching.decode,
        ("conftest.py", "test_matching.py"),
    ),
}


def code_fingerprint(entry: Entry) -> str:
    """Hash of the code that makes and stores a run, with the Python and numpy versions."""
    paths = [HERE / f for f in entry.files]
    for package in RUN_PACKAGES:
        spec = importlib.util.find_spec(package)
        if spec is None:
            raise ModuleNotFoundError(f"package of the law suite is not installed: {package}")
        for root in spec.submodule_search_locations or ():
            paths += [p for ext in ("*.py", "*.so", "*.pyd") for p in sorted(Path(root).rglob(ext))]
    digest = hashlib.sha256(f"{sys.version} numpy {version('numpy')}".encode())
    for path in paths:
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    for function in (entry.encode, entry.decode):
        digest.update(inspect.getsource(function).encode())
    return digest.hexdigest()


def result(law: Law, code: str, rows: list[dict]) -> dict:
    return {
        "law": law.name,
        "code": code,
        "axes": {a.name: {"values": list(a.values), "current": a.current} for a in law.axes},
        "checks": {
            name: {
                "label": check.label,
                "axes": list(check.axes),
                "true": list(check.true),
                "tracked": list(check.tracked),
                "controls": list(check.controls),
            }
            for name, check in law.checks.items()
        },
        "summary": summarize(law, rows),
        "points": rows,
    }


def render(data: dict) -> str:
    """JSON with one line per point."""
    head = json.dumps({**data, "points": []}, indent=1, ensure_ascii=False)
    points = ",\n".join(json.dumps(p, ensure_ascii=False) for p in data["points"])
    start, end = head.rsplit("[]", 1)
    return f"{start}[\n{points}\n]{end}\n"


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Judge a law at every point of a grid of analysis choices."
    )
    parser.add_argument("--law", required=True, choices=list(LAWS))
    parser.add_argument("--out", required=True, type=Path, help="result file (JSON)")
    parser.add_argument("--runs", type=Path, help="keep and reuse runs in this file (JSON Lines)")
    args = parser.parse_args(argv)
    for path in (args.out, args.runs):
        if path is not None and (path.is_dir() or not path.parent.is_dir()):
            parser.error(f"not a file in an existing directory: {path}")

    entry = LAWS[args.law]
    code = code_fingerprint(entry)
    store = RunStore(args.runs, entry.law.name, code, entry.source, entry.encode, entry.decode)
    points = entry.law.points()
    rows = []
    for n, point in enumerate(points, 1):
        rows += evaluate(entry.law, [point], store)
        print(f"{args.law} {n}/{len(points)}", file=sys.stderr, flush=True)
    data = result(entry.law, code, rows)
    args.out.write_text(render(data), encoding="utf-8")
    print(json.dumps(data["summary"], indent=1))


if __name__ == "__main__":
    main()
