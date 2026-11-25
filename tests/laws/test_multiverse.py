"""The multiverse tool agrees with the law tests at the suite's own constants.

Only the current point of the grid is run here (the whole grid takes
minutes); the remaining tests use made-up session counts.
"""

from __future__ import annotations

import json
import math
from dataclasses import replace
from pathlib import Path

import multiverse
import multiverse_matching as mm
import pytest
import test_matching
from conftest import SEEDS
from expectations import MATCHING, expectation
from multiverse_grid import Axis, Check, Law, RunStore, evaluate, roles, summarize
from test_matching import Condition

GRID = mm.LAW


def counts(responses: tuple[int, int], reinforcers: tuple[int, int]) -> Condition:
    return Condition(responses, reinforcers, math.inf, 0)


@pytest.fixture(scope="module")
def current() -> dict:
    return evaluate(GRID, [GRID.current_point()], test_matching.subject_sessions)[0]


# --- the matching grid ---


def test_the_matching_grid_has_108_points_and_54_distinct_ones_for_m2() -> None:
    assert len(GRID.points()) == 108
    for check, n in {"M1": 108, "M2": 54}.items():
        assert len({GRID.effective_key(check, p) for p in GRID.points()}) == n


def test_the_matching_axes() -> None:
    assert {a.name: a.values for a in GRID.axes} == {
        "pooled": (3, 5, 7),
        "sessions": (10, 20, 30),
        "combining": ("ratio of sums", "mean of sessions"),
        "fit": ("least squares", "Theil-Sen"),
        "seeds": ("0-9", "10-19", "20-29"),
    }
    assert GRID.checks["M1"].axes == ("pooled", "sessions", "combining", "fit", "seeds")
    assert GRID.checks["M2"].axes == ("pooled", "sessions", "combining", "seeds")


def test_the_current_constants_are_one_point_of_the_grid() -> None:
    point = GRID.current_point()
    assert GRID.points().count(point) == 1
    assert point["pooled"] == test_matching.POOLED
    assert point["sessions"] == test_matching.SESSIONS
    assert mm.SEED_SETS[point["seeds"]] == SEEDS
    assert point["combining"] == "ratio of sums"
    assert point["fit"] == "least squares"


def test_seed_sets_do_not_overlap() -> None:
    seeds = [s for group in mm.SEED_SETS.values() for s in group]
    assert len(seeds) == len(set(seeds))


# --- the current point against the law tests ---


@pytest.mark.parametrize("subject", ["MatchingSubject", "RaCSubject"])
@pytest.mark.parametrize("check", ["M1", "M2"])
def test_the_current_point_repeats_the_law_test(current: dict, subject: str, check: str) -> None:
    ok, detail = test_matching.CHECKS[check](subject)
    row = current["checks"][check]["subjects"][subject]
    assert row["ok"] is ok
    assert row["detail"] == detail


@pytest.mark.parametrize("check", ["M1", "M2"])
def test_the_current_point_fails_the_control_as_the_law_test_does(
    current: dict, check: str
) -> None:
    # The control runs POOLED sessions here and one in the law test, so only
    # the verdict is compared.
    ok, _ = test_matching.CHECKS[check]("VirtualSubject")
    assert ok is False
    assert current["checks"][check]["subjects"]["VirtualSubject"]["ok"] is ok


def test_the_judgement_holds_at_the_current_point(current: dict) -> None:
    assert current["checks"]["M1"]["holds"] is True
    assert current["checks"]["M2"]["holds"] is True
    assert current["holds"] is True


def test_expected_failures_are_tracked_and_not_judged(current: dict) -> None:
    assert "M1" in expectation(MATCHING, "RaCSubject").xfail
    m1, m2 = GRID.checks["M1"], GRID.checks["M2"]
    assert (m1.true, m1.tracked) == (("MatchingSubject",), ("RaCSubject",))
    assert (m2.true, m2.tracked) == (("MatchingSubject", "RaCSubject"), ())
    assert m1.controls == m2.controls == ("VirtualSubject",)
    assert current["checks"]["M1"]["subjects"]["RaCSubject"]["ok"] is False


# --- analysis choices on made-up counts ---

# Three conditions, two sessions each, perfect matching except in the last session.
SESSIONS = [
    [counts((100, 100), (30, 30)), counts((200, 100), (20, 10))],
    [counts((200, 100), (40, 20)), counts((200, 100), (40, 20))],
    [counts((500, 100), (50, 10)), counts((500, 100), (50, 10))],
]


def test_ratio_of_sums_adds_the_counts_first() -> None:
    x, y = mm.ratios(SESSIONS, "ratio of sums")
    assert (x[0], y[0]) == (50 / 40, 300 / 200)


def test_mean_of_sessions_averages_the_log_ratios() -> None:
    x, y = mm.ratios(SESSIONS, "mean of sessions")
    assert math.log(y[0]) == pytest.approx((math.log(1) + math.log(2)) / 2)
    assert math.log(x[0]) == pytest.approx((math.log(1) + math.log(2)) / 2)


def test_deviation_of_the_session_mean_averages_the_proportions() -> None:
    sessions = [[counts((90, 10), (30, 30)), counts((100, 300), (45, 15))]]
    assert mm.deviations(sessions, "ratio of sums")[0] == pytest.approx(75 / 120 - 190 / 500)
    assert mm.deviations(sessions, "mean of sessions")[0] == pytest.approx(
        abs((0.9 + 0.25) / 2 - (0.5 + 0.75) / 2)
    )


def test_theil_sen_is_the_median_of_the_pairwise_slopes() -> None:
    # Pairwise slopes 1, 2.5, 4; then 1, -2 (the pair with equal x is skipped).
    assert mm.theil_sen([0.0, 1.0, 2.0], [0.0, 1.0, 5.0]) == pytest.approx(2.5)
    assert mm.theil_sen([0.0, 0.0, 1.0], [0.0, 3.0, 1.0]) == pytest.approx(-0.5)


@pytest.mark.parametrize("fit", ["least squares", "Theil-Sen"])
def test_equal_reinforcer_ratios_have_no_sensitivity(fit: str) -> None:
    same = [[counts((100 * k, 100), (30, 30))] for k in (1, 2, 5)]
    assert mm.sensitivity(same, "ratio of sums", fit) is None


# One session per condition: log2 of the reinforcer ratios 0, 1, 2 and of the response
# ratios 0, 2, 3 -> least-squares slope 1.5, pairwise slopes 2, 1.5, 1.
BENT = [[counts((b, 100), (r, 10))] for b, r in ((100, 10), (400, 20), (800, 40))]
# The last condition is an outlier, so the two fits differ.
OUTLIER = [
    [counts((b, 100), (r, 10))] for b, r in ((100, 10), (200, 20), (400, 40), (12800, 80))
]


def test_sensitivity_is_the_slope_of_responses_on_reinforcers_in_logs() -> None:
    for fit in ("least squares", "Theil-Sen"):
        assert mm.sensitivity(BENT, "ratio of sums", fit) == pytest.approx(1.5)
    # log2 ratios: x 0, 1, 2, 3; y 0, 1, 2, 7.
    assert mm.sensitivity(OUTLIER, "ratio of sums", "least squares") == pytest.approx(2.2)
    assert mm.sensitivity(OUTLIER, "ratio of sums", "Theil-Sen") == pytest.approx(
        (1 + 7 / 3) / 2
    )


# --- each axis reaches the run or the measure ---


@pytest.mark.parametrize("pooled", [3, 5, 7])
@pytest.mark.parametrize("sessions", [10, 20, 30])
def test_the_runs_of_a_point(pooled: int, sessions: int) -> None:
    point = {**GRID.current_point(), "pooled": pooled, "sessions": sessions, "seeds": "10-19"}
    for check in GRID.checks.values():
        for subject in ("MatchingSubject", "RaCSubject"):
            assert check.runs(subject, point) == [(s, sessions) for s in range(10, 20)]
        assert check.runs("VirtualSubject", point) == [(s, pooled) for s in range(10, 20)]


def drifting_run() -> list[list[Condition]]:
    """Ten sessions per condition whose ratios change from session to session."""
    return [
        [counts((100 * (c + 1) + 37 * s * s, 100), (10 * (c + 1) + s, 10)) for s in range(10)]
        for c in range(4)
    ]


def test_every_measure_axis_changes_the_measure() -> None:
    run, seen = drifting_run(), set()
    for pooled in (3, 5, 7):
        for how in ("ratio of sums", "mean of sessions"):
            tail = [rows[-pooled:] for rows in run]
            for fit in ("least squares", "Theil-Sen"):
                point = {"pooled": pooled, "combining": how, "fit": fit}
                (value,) = GRID.checks["M1"].measure([run], point)
                assert value == mm.sensitivity(tail, how, fit)
                seen.add(round(value, 9))
            point = {"pooled": pooled, "combining": how}
            assert GRID.checks["M2"].measure([run, run], point) == mm.deviations(tail, how) * 2
    assert len(seen) == 12


def test_the_margin_is_the_distance_to_the_nearest_threshold() -> None:
    m1, m2 = GRID.checks["M1"], GRID.checks["M2"]
    assert m1.margin([0.90, 1.00], {}) == pytest.approx(0.07)
    assert m1.margin([0.95, 1.09], {}) == pytest.approx(0.02)
    assert m1.margin([0.95, 0.80], {}) == pytest.approx(-0.03)
    assert m2.margin([0.01, 0.04], {}) == pytest.approx(0.06)
    assert m2.margin([0.01, 0.13], {}) == pytest.approx(-0.03)


@pytest.mark.parametrize("how", ["ratio of sums", "mean of sessions"])
def test_a_key_without_reinforcers_is_not_computable(how: str) -> None:
    sessions = [*SESSIONS[:2], [counts((500, 100), (60, 0))]]
    assert mm.ratios(sessions, how) is None
    assert mm.sensitivity(sessions, how, "least squares") is None


def test_only_the_session_without_reinforcers_is_lost_to_the_session_mean() -> None:
    sessions = [*SESSIONS[:2], [counts((500, 100), (60, 0)), counts((500, 100), (50, 10))]]
    assert mm.sensitivity(sessions, "mean of sessions", "least squares") is None
    assert mm.sensitivity(sessions, "ratio of sums", "least squares") is not None


def test_a_key_without_responses_is_not_computable() -> None:
    for how in ("ratio of sums", "mean of sessions"):
        sessions = [*SESSIONS[:2], [counts((500, 0), (60, 10))]]
        assert mm.sensitivity(sessions, how, "least squares") is None


def test_a_session_without_reinforcers_has_no_deviation() -> None:
    sessions = [[counts((90, 10), (0, 0))], [counts((90, 10), (9, 1))]]
    for how in ("ratio of sums", "mean of sessions"):
        assert mm.deviations(sessions, how) == [None, pytest.approx(0.0)]


# --- judgement and summary on a made-up law ---

TRUE, RAC, CONTROL = "MatchingSubject", "RaCSubject", "VirtualSubject"


def toy_check(**changes: object) -> Check:
    """Two values per subject: the run times the factor axis (0: not computable)."""
    check = Check(
        axes=("factor",),
        label="toy",
        true=(TRUE, RAC),
        tracked=(),
        controls=(CONTROL,),
        runs=lambda subject, point: [(0, 1), (1, 1)],
        measure=lambda runs, point: [v * point["factor"] or None for v in runs],
        verdict=lambda values, point: (all(v > 0 for v in values), "toy"),
        margin=lambda values, point: min(values),
    )
    return replace(check, **changes)


def toy_law(**checks: Check) -> Law:
    return Law(
        name=MATCHING,
        axes=(Axis("factor", (1, -1, 0), 1), Axis("unused", ("a", "b"), "a")),
        checks=checks or {"C": toy_check()},
    )


def toy_source(subject: str, seed: int, sessions: int) -> float:
    return -1.0 if subject == CONTROL else 1.0


def at_current(law: Law, source: object = toy_source) -> dict:
    return evaluate(law, [law.current_point()], source)[0]


def test_the_summary_counts_held_broken_and_not_computable_points() -> None:
    law = toy_law()
    rows = evaluate(law, law.points(), toy_source)
    by_factor = {r["point"]["factor"]: r for r in rows}
    assert by_factor[1]["holds"] is True
    assert by_factor[-1]["holds"] is False
    assert by_factor[0]["holds"] is None
    s = summarize(law, rows)
    assert s["checks"]["C"] == {"points": 3, "held": 1, "broken": 1, "not_computable": 1}
    assert s["law"] == {"points": 3, "held": 1, "broken": 1, "not_computable": 1}


def test_one_value_that_cannot_be_computed_is_not_dropped() -> None:
    law = toy_law(C=toy_check(measure=lambda runs, point: [runs[0], None]))
    row = at_current(law)["checks"]["C"]
    assert row["subjects"][TRUE] == {"ok": None, "not_computable": 1, "values": [1.0, None]}
    assert row["holds"] is None


def test_a_row_records_the_values_and_the_margin() -> None:
    row = at_current(toy_law(C=toy_check(measure=lambda runs, point: [2 / 3, 0.5])))
    assert row["checks"]["C"]["subjects"][TRUE] == {
        "ok": True,
        "not_computable": 0,
        "values": [0.666667, 0.5],
        "detail": "toy",
        "margin": 0.5,
    }


def test_a_control_that_passes_breaks_the_judgement() -> None:
    row = at_current(toy_law(), lambda *_: 1.0)
    assert row["checks"]["C"]["true_pass"] is True
    assert row["checks"]["C"]["control_fail"] is False
    assert row["holds"] is False


def test_a_true_subject_that_fails_breaks_the_judgement() -> None:
    row = at_current(toy_law(), lambda subject, *_: 1.0 if subject == TRUE else -1.0)
    assert row["checks"]["C"]["true_pass"] is False
    assert row["holds"] is False


def broken() -> Check:
    return toy_check(verdict=lambda values, point: (False, "toy"))


def not_computable() -> Check:
    return toy_check(measure=lambda runs, point: [None])


@pytest.mark.parametrize("order", [1, -1])
def test_a_check_that_fails_is_not_hidden_by_one_that_is_not_computable(order: int) -> None:
    checks = [("A", broken()), ("B", not_computable())][::order]
    assert at_current(toy_law(**dict(checks)))["holds"] is False


def test_every_judged_check_must_hold() -> None:
    assert at_current(toy_law(A=broken(), B=toy_check()))["holds"] is False
    assert at_current(toy_law(A=toy_check(), B=broken()))["holds"] is False
    assert at_current(toy_law(A=not_computable(), B=toy_check()))["holds"] is None


def test_a_true_subject_that_fails_is_not_hidden_by_the_control() -> None:
    law = toy_law(C=toy_check(measure=lambda runs, p: [None] if runs[0] == 0 else runs))
    row = at_current(law, lambda subject, *_: 0 if subject == CONTROL else -1.0)
    assert row["checks"]["C"]["control_fail"] is None
    assert row["holds"] is False


def test_a_tracked_subject_is_summarized_apart() -> None:
    # A check without true subjects is recorded and takes no part in the judgement.
    tracked = toy_check(true=(), tracked=(RAC,), controls=())
    law = toy_law(T=tracked, C=toy_check())
    s = summarize(law, evaluate(law, law.points(), toy_source))
    assert list(s["checks"]) == ["C"]
    assert s["law"]["held"] == 1
    assert s["tracked"] == {
        "T": {RAC: {"points": 3, "failed": 1, "passed": 1, "not_computable": 1}}
    }


def test_the_verdict_and_the_margin_see_the_point() -> None:
    law = toy_law(
        C=toy_check(
            verdict=lambda v, point: (point["factor"] == 1, ""), margin=lambda v, p: p["factor"]
        )
    )
    row = at_current(law)["checks"]["C"]["subjects"][TRUE]
    assert (row["ok"], row["margin"]) == (True, 1.0)


def test_a_check_is_judged_once_per_combination_of_its_axes_and_sees_no_other_axis() -> None:
    seen: list[dict] = []

    def verdict(values: object, point: dict) -> tuple[bool, str]:
        seen.append(dict(point))
        return True, ""

    law = toy_law(C=toy_check(true=(TRUE,), verdict=verdict))
    evaluate(law, law.points(), lambda *_: 1.0)
    # Two subjects at the two computable values of the only axis the check names.
    assert seen == [{"factor": 1}, {"factor": 1}, {"factor": -1}, {"factor": -1}]


def test_a_value_json_cannot_hold_is_recorded_as_text() -> None:
    law = toy_law(C=toy_check(measure=lambda runs, point: [math.inf, -math.inf]))
    subject = at_current(law)["checks"]["C"]["subjects"][TRUE]
    assert (subject["values"], subject["margin"]) == (["inf", "-inf"], "-inf")


def test_a_grid_that_cannot_be_judged_is_refused() -> None:
    with pytest.raises(ValueError, match="control"):
        toy_check(controls=())
    with pytest.raises(ValueError, match="no judged check"):
        toy_law(C=toy_check(true=()))
    with pytest.raises(ValueError, match="unknown axes"):
        toy_law(C=toy_check(axes=("nope",)))
    with pytest.raises(ValueError, match="current"):
        Axis("a", (1, 2), 3)
    with pytest.raises(ValueError, match="no values"):
        at_current(toy_law(C=toy_check(measure=lambda runs, point: [])))


# --- run store ---


class FakeRuns:
    def __init__(self) -> None:
        self.calls: list[tuple] = []

    def __call__(self, subject: str, seed: int, sessions: int) -> list[list[Condition]]:
        self.calls.append((subject, seed, sessions))
        return [[counts((seed, 2), (3, sessions))], [Condition((5, 6), (7, 8), 1.5, 2)]]


def store(path: Path, runs: FakeRuns, *, code: str = "code-1", law: str = MATCHING) -> RunStore:
    return RunStore(path, law, code, runs, mm.encode, mm.decode)


def test_the_run_store_keeps_runs_and_reads_them_back(tmp_path: Path) -> None:
    path, runs = tmp_path / "runs.jsonl", FakeRuns()
    keys = [("MatchingSubject", 3, 10), ("MatchingSubject", 3, 20), ("RaCSubject", 4, 10)]
    made = [store(path, runs)(*key) for key in keys]
    again = store(path, runs)
    assert [again(*key) for key in keys] == made
    assert runs.calls == keys


@pytest.mark.parametrize("other", [{"code": "code-2"}, {"law": "another law"}])
def test_the_run_store_ignores_runs_of_other_code_or_another_law(
    tmp_path: Path, other: dict
) -> None:
    path, runs = tmp_path / "runs.jsonl", FakeRuns()
    store(path, runs)("MatchingSubject", 3, 10)
    store(path, runs, **other)("MatchingSubject", 3, 10)
    assert len(runs.calls) == 2


def test_a_cut_last_line_is_replaced_by_the_next_run(tmp_path: Path) -> None:
    path, runs = tmp_path / "runs.jsonl", FakeRuns()
    store(path, runs)("MatchingSubject", 3, 10)
    cut = path.read_text(encoding="utf-8") * 2
    path.write_text(cut[:-20], encoding="utf-8")
    opened = store(path, runs)
    assert path.read_text(encoding="utf-8") == cut[:-20]  # reading changes nothing
    opened("RaCSubject", 3, 10)
    last = store(path, runs)
    last("MatchingSubject", 3, 10)
    last("RaCSubject", 3, 10)
    assert len(runs.calls) == 2


@pytest.mark.parametrize("line", ["not json", "{}", "3", "null"])
def test_a_line_that_is_not_a_run_is_an_error(tmp_path: Path, line: str) -> None:
    path = tmp_path / "runs.jsonl"
    path.write_text(line + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="runs.jsonl:1"):
        store(path, FakeRuns())


def test_the_code_fingerprint_covers_the_suite_files_and_the_stored_format(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entry = multiverse.LAWS["matching"]
    assert entry.files == ("conftest.py", "test_matching.py")
    base = multiverse.code_fingerprint(entry)
    assert base == multiverse.code_fingerprint(entry)
    assert multiverse.code_fingerprint(replace(entry, decode=mm.encode)) != base
    for changed in entry.files:
        for name in entry.files:
            text = (multiverse.HERE / name).read_text(encoding="utf-8")
            (tmp_path / name).write_text(text + "#" * (name == changed), encoding="utf-8")
        with monkeypatch.context() as patch:
            patch.setattr(multiverse, "HERE", tmp_path)
            assert multiverse.code_fingerprint(entry) != base
    monkeypatch.setattr(multiverse, "RUN_PACKAGES", multiverse.RUN_PACKAGES[:-1])
    assert multiverse.code_fingerprint(entry) != base


# --- command line ---


@pytest.fixture
def toy_command(monkeypatch: pytest.MonkeyPatch) -> list[tuple]:
    calls: list[tuple] = []

    def source(*key: object) -> float:
        calls.append(key)
        return toy_source(*key)

    entry = multiverse.Entry(toy_law(), source, plain, plain, ())
    monkeypatch.setattr(multiverse, "LAWS", {"matching": entry})
    return calls


def plain(value: float) -> float:
    return value


def test_the_command_writes_one_row_per_point(tmp_path: Path, toy_command: list) -> None:
    out = tmp_path / "r.json"
    multiverse.main(["--law", "matching", "--out", str(out)])
    first = out.read_text(encoding="utf-8")
    result = json.loads(first)
    assert result["law"] == MATCHING
    assert [p["point"]["factor"] for p in result["points"]] == [1, 1, -1, -1, 0, 0]
    assert result["summary"]["law"]["points"] == 3
    assert result["axes"]["factor"] == {"values": [1, -1, 0], "current": 1}
    assert result["checks"]["C"]["controls"] == [CONTROL]
    multiverse.main(["--law", "matching", "--out", str(out)])
    assert out.read_text(encoding="utf-8") == first


def test_code_that_changes_while_a_law_runs_is_an_error(toy_command: list) -> None:
    with pytest.raises(RuntimeError, match="changed"):
        multiverse.compute("matching", None, "code of another version")


def test_the_command_continues_from_the_run_file(tmp_path: Path, toy_command: list) -> None:
    out, runs = tmp_path / "r.json", tmp_path / "runs.jsonl"
    args = ["--law", "matching", "--out", str(out), "--runs", str(runs)]
    multiverse.main(args)
    first, made = out.read_text(encoding="utf-8"), len(toy_command)
    assert made == 6  # three subjects, two runs each
    multiverse.main(args)
    assert len(toy_command) == made
    assert out.read_text(encoding="utf-8") == first


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["--out", "{dir}"],
        ["--out", "{dir}/missing/r.json"],
        ["--out", "{dir}/r.json", "--runs", "{dir}/missing/runs.jsonl"],
    ],
)
def test_a_bad_output_path_is_refused_before_any_run(
    tmp_path: Path, toy_command: list, args: list[str]
) -> None:
    with pytest.raises(SystemExit):
        multiverse.main(["--law", "matching", *(a.format(dir=tmp_path) for a in args)])
    assert toy_command == []


def test_roles_follow_the_expectation_table() -> None:
    assert roles(MATCHING, "M1") == {"true": (TRUE,), "tracked": (RAC,), "controls": (CONTROL,)}


def test_the_command_runs_the_law_test_subjects() -> None:
    entry = multiverse.LAWS["matching"]
    assert entry.law is GRID
    assert entry.source is test_matching.subject_sessions.__wrapped__
