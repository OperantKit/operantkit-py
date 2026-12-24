"""Run the probabilistic reversal example and check its record and its README table.

The directions compared with the published results are not asserted to hold:
the README reports them as they came out, and the tests only check that it
reports what the script prints.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "probabilistic_reversal"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


@pytest.fixture(scope="module")
def example() -> ModuleType:
    path = EXAMPLE / "run.py"
    spec = importlib.util.spec_from_file_location("example_probabilistic_reversal", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> list[tuple[dict[str, object], Path]]:
    """The command, run twice."""
    results = []
    for name in ("a", "b"):
        out_dir = tmp_path_factory.mktemp(name)
        done = subprocess.run(
            [sys.executable, str(EXAMPLE / "run.py"), "--out-dir", str(out_dir)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stderr
        report = json.loads(done.stdout)
        del report["png"], report["csv"]
        results.append((report, out_dir))
    return results


def test_command_writes_csv_and_png(runs: list[tuple[dict[str, object], Path]]) -> None:
    _, out_dir = runs[0]
    assert (out_dir / "probabilistic_reversal.png").read_bytes()[:8] == PNG_MAGIC
    lines = (out_dir / "probabilistic_reversal.csv").read_text().splitlines()
    assert lines[0] == "trial,choice,reinforced,richer_side"
    assert len(lines) == 201


def test_command_is_reproducible(runs: list[tuple[dict[str, object], Path]]) -> None:
    (first, a), (second, b) = runs
    assert first == second
    csv = "probabilistic_reversal.csv"
    assert (a / csv).read_bytes() == (b / csv).read_bytes() == (EXAMPLE / csv).read_bytes()


@pytest.mark.parametrize("name", ["README.md", "README.ja.md"])
def test_readme_tables_match_the_output(
    example: ModuleType, runs: list[tuple[dict[str, object], Path]], name: str
) -> None:
    text = (EXAMPLE / name).read_text(encoding="utf-8")
    report, _ = runs[0]
    for row in example.table_rows(report):
        assert row in text, row


def test_sessions_follow_the_contingency(example: ModuleType) -> None:
    sessions = example.run_subject(seed=0)
    assert len(sessions) == example.SESSIONS
    for s in sessions:
        assert len(s.choices) == len(s.reinforced) == len(s.richer) == example.TRIALS
        # The sides reverse after, and only after, eight choices of the richer
        # side in a row, whether or not they were reinforced.
        run = 0
        for i in range(len(s.choices) - 1):
            run = run + 1 if s.choices[i] == s.richer[i] else 0
            reverses = run == example.CRITERION
            assert (s.richer[i + 1] != s.richer[i]) == reverses, i
            if reverses:
                run = 0


def test_deterministic_contingency_reinforces_only_the_richer_side(example: ModuleType) -> None:
    for s in example.run_subject(seed=0, high=1.0, low=0.0):
        assert all(
            r == (c == side) for c, r, side in zip(s.choices, s.reinforced, s.richer, strict=True)
        )


def test_choices_to_criterion_counts_each_completed_phase(example: ModuleType) -> None:
    a, b = "choice_0", "choice_1"
    # One error, then the criterion of 8; reversal; two errors, then 8.
    session = example.Session(
        choices=[b, *[a] * 8, a, a, *[b] * 8, a],
        reinforced=[False] * 20,
        richer=[*[a] * 9, *[b] * 10, a],
    )
    assert example.choices_to_criterion(session) == [9, 10]


def test_random_control_does_not_follow_the_outcome(
    runs: list[tuple[dict[str, object], Path]],
) -> None:
    # Choices made at random are as likely to repeat after a reinforcer as
    # without one, so the first comparison must fail for them.
    report, _ = runs[0]
    control = report["random"]
    assert abs(control["win_stay"] - 0.5) < 0.05
    assert abs(control["lose_shift"] - 0.5) < 0.05
    assert not report["comparisons"]["stay_after_reinforcer"]["random_holds"]
