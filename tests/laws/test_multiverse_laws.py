"""The FI, ratio-versus-interval and aversive-control grids agree with the law tests.

As in ``test_multiverse.py``, only the current point of each grid is run.
"""

from __future__ import annotations

import json
import math
from dataclasses import astuple, replace
from statistics import fmean, median

import multiverse
import multiverse_aversive_control as mav
import multiverse_fi_scallop as mfi
import multiverse_ratio_vs_interval as mrv
import pytest
import test_aversive_control as av
import test_fi_scallop as fi
import test_ratio_vs_interval as rv
from conftest import FH_SEED, SEEDS, intervals
from expectations import FI_SCALLOP, RATIO_VS_INTERVAL, expectation
from multiverse_grid import SEED_SETS, Law, evaluate

LAWS = {"fi-scallop": mfi.LAW, "ratio-vs-interval": mrv.LAW, "aversive-control": mav.LAW}


def current_row(name: str) -> dict:
    law = LAWS[name]
    return evaluate(law, [law.current_point()], multiverse.LAWS[name].source)[0]


@pytest.fixture(scope="module")
def fi_row() -> dict:
    return current_row("fi-scallop")


@pytest.fixture(scope="module")
def rv_row() -> dict:
    return current_row("ratio-vs-interval")


# --- the grids ---


def distinct(law: Law, check: str) -> int:
    return len({law.effective_key(check, p) for p in law.points()})


def test_the_number_of_points_of_each_check() -> None:
    counts = {name: {c: distinct(law, c) for c in law.checks} for name, law in LAWS.items()}
    assert counts == {
        "fi-scallop": {"F1": 36, "F2": 6, "F2aux": 6, "F3": 36, "F4": 6},
        "ratio-vs-interval": {"V1": 81, "V2": 81, "V3": 18},
        "aversive-control": {"P1": 9, "A1": 9},
    }


def test_the_axes() -> None:
    assert {name: {a.name: a.values for a in law.axes} for name, law in LAWS.items()} == {
        "fi-scallop": {
            "min_responses": (4, 8, 12),
            "grid": (100, 200, 400),
            "averaging": ("median", "mean"),
            "first_interval": ("kept", "dropped"),
            "seeds": ("0-9", "10-19", "20-29"),
        },
        "ratio-vs-interval": {
            "reinforcers": (60, 90, 120),
            "yoked_seed_offset": (100, 200, 300),
            "fh_seed": (42, 43, 44),
            "interpolation": ("log", "linear"),
            "seeds": ("0-9", "10-19", "20-29"),
        },
        "aversive-control": {
            "eval_seed_offset": (1000, 2000, 3000),
            "seeds": ("0-9", "10-19", "20-29"),
        },
    }


def test_the_current_point_has_the_law_tests_constants() -> None:
    assert SEED_SETS["0-9"] == SEEDS
    assert mfi.LAW.current_point() == {
        "min_responses": fi.CURVATURE_MIN_RESPONSES,
        "grid": fi.GRID,
        "averaging": "median",
        "first_interval": "kept",
        "seeds": "0-9",
    }
    assert mrv.LAW.current_point() == {
        "reinforcers": rv.REINFORCERS,
        "yoked_seed_offset": rv.YOKED_SEED_OFFSET,
        "fh_seed": FH_SEED,
        "interpolation": "log",
        "seeds": "0-9",
    }
    assert mav.LAW.current_point() == {
        "eval_seed_offset": av.EVAL_SEED_OFFSET,
        "seeds": "0-9",
    }


def test_the_roles() -> None:
    def who(law: Law, check: str) -> tuple:
        c = law.checks[check]
        return c.true, c.tracked, c.controls

    for check in mfi.LAW.checks:
        assert who(mfi.LAW, check) == (("ScallopSubject",), ("MprSubject",), ("VirtualSubject",))
    both = ("IrtCopyistSubject", "MprSubject")
    assert who(mrv.LAW, "V1") == (both, (), ("VirtualSubject",))
    # The control passes V2 too, so it does not discriminate: recorded, not judged.
    assert who(mrv.LAW, "V2") == ((), (*both, "VirtualSubject"), ())
    assert who(mrv.LAW, "V3") == ((), both, ("VirtualSubject",))
    assert who(mav.LAW, "P1") == (("q",), (), ("random",))
    assert who(mav.LAW, "A1") == ((), ("q",), ("random",))


# --- the current point against the law tests ---


@pytest.mark.parametrize("check", list(fi.CHECKS))
@pytest.mark.parametrize("subject", list(fi.SUBJECTS))
def test_the_current_fi_point_repeats_the_law_test(
    fi_row: dict, subject: str, check: str
) -> None:
    row = fi_row["checks"][check]["subjects"][subject]
    assert (row["ok"], row["detail"]) == fi.CHECKS[check](subject)


@pytest.mark.parametrize("check", list(rv.CHECKS))
@pytest.mark.parametrize("subject", list(rv.SUBJECTS))
def test_the_current_ratio_point_repeats_the_law_test(
    rv_row: dict, subject: str, check: str
) -> None:
    row = rv_row["checks"][check]["subjects"][subject]
    assert (row["ok"], row["detail"]) == rv.CHECKS[check](subject)


def test_the_judgement_holds_at_the_current_fi_and_ratio_points(
    fi_row: dict, rv_row: dict
) -> None:
    assert fi_row["holds"] is True
    assert rv_row["holds"] is True


def test_expected_failures_fail_at_the_current_point(fi_row: dict, rv_row: dict) -> None:
    for law, row in ((FI_SCALLOP, fi_row), (RATIO_VS_INTERVAL, rv_row)):
        for subject in ("MprSubject", "IrtCopyistSubject"):
            for check in expectation(law, subject).xfail:
                assert row["checks"][check]["subjects"][subject]["ok"] is False


def test_an_aversive_run_repeats_the_law_tests_session(monkeypatch: pytest.MonkeyPatch) -> None:
    # One trained subject per law; training the whole current point takes minutes.
    monkeypatch.setattr(av, "SEEDS", (3,))
    monkeypatch.setattr(av, "PUNISHMENTS", (0.03,))
    monkeypatch.setattr(av, "RS_LEVELS", (20.0,))
    source = multiverse.LAWS["aversive-control"].source
    first = mav.EVAL_OFFSETS.index(av.EVAL_SEED_OFFSET)
    for subject in ("q", "random"):
        assert source(subject, "P1", 0.03, 3)[first] == av.punished_sessions(subject)[0.03][0]
        assert source(subject, "A1", 20.0, 3)[first] == av.avoidance_sessions(subject)[20.0][0]


def test_the_random_control_fails_both_aversive_checks() -> None:
    source = multiverse.LAWS["aversive-control"].source
    point = mav.LAW.current_point()
    for name, sessions in (
        ("P1", lambda: av.suppression(av.punished_sessions("random"))),
        ("A1", lambda: av.response_rates(av.avoidance_sessions("random"))),
    ):
        check = mav.LAW.checks[name]
        values = check.measure([source("random", *k) for k in check.runs("random", point)], point)
        assert list(zip(*values)) == [tuple(v) for v in sessions().values()]
        assert check.verdict(values, point)[0] is False


# --- each axis reaches the run or the measure ---


def test_the_runs_of_a_ratio_point() -> None:
    point = {"reinforcers": 60, "yoked_seed_offset": 300, "fh_seed": 44, "seeds": "20-29"}
    for check in ("V1", "V2"):
        assert mrv.LAW.checks[check].runs("MprSubject", point) == [
            (s, 25, 60, 300, 44) for s in range(20, 30)
        ]
    point = {"fh_seed": 43, "seeds": "10-19", "interpolation": "log"}
    runs = mrv.LAW.checks["V3"].runs("MprSubject", point)
    assert runs == [(s, v, 90, 100, 43) for s in range(10, 20) for v in rv.SWEEP_RATIOS]


def test_every_ratio_run_choice_changes_the_run() -> None:
    base = (1, 25, 60, 100, 42)
    runs = {mrv.run("IrtCopyistSubject", *base)}
    for i, value in ((0, 2), (1, 10), (2, 90), (3, 200), (4, 43)):
        changed = (*base[:i], value, *base[i + 1 :])
        runs.add(mrv.run("IrtCopyistSubject", *changed))
    assert len(runs) == 6


def test_the_measures_of_a_ratio_point() -> None:
    runs = [(100.0, 1.9), (110.0, 2.1)]
    assert mrv.LAW.checks["V1"].measure(runs, {}) == [1.9, 2.1]
    assert mrv.LAW.checks["V2"].measure(runs, {}) == [100.0, 110.0]


def test_convergence_is_interpolated_on_the_chosen_scale_per_seed() -> None:
    n = len(rv.SWEEP_RATIOS)
    # The ratio falls from 1.2 to 1.0 between 100 and 400 per hour: halfway to 1.1.
    falling = [(100.0, 1.2), (400.0, 1.0), *((500.0 + i, 1.0) for i in range(n - 2))]
    flat = [(10.0 + i, 1.5) for i in range(n)]
    measure = mrv.LAW.checks["V3"].measure
    assert measure([*falling, *flat], {"interpolation": "log"}) == [
        pytest.approx(200.0),
        math.inf,
    ]
    assert measure([*falling, *flat], {"interpolation": "linear"}) == [
        pytest.approx(250.0),
        math.inf,
    ]


def test_the_ratio_margins() -> None:
    v1, v2, v3 = (mrv.LAW.checks[c].margin for c in ("V1", "V2", "V3"))
    assert v1([1.2, 1.8, 2.0], {}) == pytest.approx(0.2)  # the lowest pair
    assert v1([1.4, 1.6, 2.0], {}) == pytest.approx(0.1)  # the median
    assert v2([100.0, 310.0], {}) == pytest.approx(-10.0)
    assert v3([350.0], {}) == pytest.approx(50.0)
    assert v3([math.inf], {}) == -math.inf


# Two 100-s intervals; only the second has more than eight responses.
FI_RUN = (
    (0.0, 100.0, (30.0, 70.0, 80.0, 85.0, 90.0)),
    (100.0, 200.0, (150.0, 160.0, 170.0, 175.0, 180.0, 185.0, 190.0, 195.0, 198.0, 200.0)),
    (200.0, 300.0, (220.0, 240.0, 260.0, 270.0, 275.0, 280.0, 285.0, 290.0, 300.0)),
)
FI_POINT = mfi.LAW.current_point()


def fi_value(check: str, **changes: object) -> float:
    (value,) = mfi.LAW.checks[check].measure([FI_RUN], {**FI_POINT, **changes})
    return value


def test_the_fi_measures_use_the_chosen_analysis() -> None:
    by_interval = [fi.two_state_fits([iv], 200)[0].break_fraction for iv in FI_RUN]
    assert fi_value("F1") == median(by_interval)
    assert fi_value("F1", averaging="mean") == fmean(by_interval)
    assert fi_value("F1", first_interval="dropped") == median(by_interval[1:])
    grids = {fi_value("F1", grid=g, averaging="mean") for g in (100, 200, 400)}
    assert len(grids) > 1
    assert fi_value("F1", grid=100) == median(
        fi.two_state_fits([iv], 100)[0].break_fraction for iv in FI_RUN
    )
    curves = [fi.curvatures([iv], 0)[0] for iv in FI_RUN]
    assert fi_value("F3", min_responses=4) == median(curves)
    assert fi_value("F3", min_responses=8) == median(curves[1:])
    assert fi_value("F3", min_responses=8, averaging="mean") == fmean(curves[1:])
    assert fi_value("F3", min_responses=4, first_interval="dropped") == median(curves[1:])
    assert fi_value("F3", min_responses=12) is None


def test_the_fi_segment_measures_use_the_kept_intervals() -> None:
    for check, of in (
        ("F2", fi.increase_fraction),
        ("F2aux", fi.fifth_to_first_ratio),
        ("F4", fi.late_peaks),
    ):
        assert fi_value(check) == of(fi.segments_of(FI_RUN))
        assert fi_value(check, first_interval="dropped") == of(fi.segments_of(FI_RUN[1:]))


def test_late_peaks_need_the_same_share_of_fewer_intervals() -> None:
    f4 = mfi.LAW.checks["F4"]
    for kept, low, high in (("kept", 23, 24), ("dropped", 23, 24)):
        point = {**FI_POINT, "first_interval": kept}
        assert f4.verdict([low], point)[0] is False
        assert f4.verdict([high], point)[0] is True
    assert f4.margin([25, 24], {**FI_POINT, "first_interval": "kept"}) == pytest.approx(0.0)
    assert f4.margin([25], {**FI_POINT, "first_interval": "dropped"}) == pytest.approx(25 - 23.2)


def test_the_fi_margins() -> None:
    margin = {name: check.margin for name, check in mfi.LAW.checks.items()}
    assert margin["F1"]([0.60, 0.80], FI_POINT) == pytest.approx(0.02)
    assert margin["F2"]([0.80, 0.70], FI_POINT) == pytest.approx(-0.04)
    assert margin["F2aux"]([2.5, 3.0], FI_POINT) == pytest.approx(0.5)
    assert margin["F3"]([0.60], FI_POINT) == pytest.approx(0.04)


def test_the_runs_of_an_fi_point() -> None:
    for check in mfi.LAW.checks.values():
        assert check.runs("ScallopSubject", {**FI_POINT, "seeds": "10-19"}) == [
            (s,) for s in range(10, 20)
        ]


def test_an_fi_run_is_the_intervals_of_the_law_tests_record() -> None:
    record = fi.fi_record(fi.SUBJECTS["MprSubject"](4))
    assert [(a, b, list(r)) for a, b, r in mfi.run("MprSubject", 4)] == intervals(record)


def aversive_session(responses: int) -> av.Session:
    return av.Session([float(t) for t in range(responses)], [], 0, [], [], 0)


def test_the_evaluation_seed_picks_the_session_of_a_run() -> None:
    # Per level one session per evaluation seed, with 100, 50, 20, 10 responses plus the index.
    runs = [tuple(aversive_session(n + i) for i in range(3)) for n in (100, 50, 20, 10)]
    measure = mav.LAW.checks["P1"].measure
    for i, offset in enumerate((1000, 2000, 3000)):
        (value,) = measure(runs, {"eval_seed_offset": offset})
        assert value == pytest.approx([(n + i) / (100 + i) for n in (50, 20, 10)])
    (rates,) = mav.LAW.checks["A1"].measure(runs[:3], {"eval_seed_offset": 2000})
    assert rates == pytest.approx([10.1, 5.1, 2.1])


def test_a_baseline_without_responses_is_not_computable() -> None:
    runs = [tuple(aversive_session(n) for _ in range(3)) for n in (0, 5, 5, 5)]
    assert mav.LAW.checks["P1"].measure(runs, {"eval_seed_offset": 1000}) == [None]


def test_the_runs_of_an_aversive_point() -> None:
    point = {"eval_seed_offset": 2000, "seeds": "20-29"}
    p1 = mav.LAW.checks["P1"].runs("q", point)
    assert p1 == [("P1", p, s) for s in range(20, 30) for p in (0.0, 0.003, 0.01, 0.03)]
    a1 = mav.LAW.checks["A1"].runs("q", point)
    assert a1 == [("A1", rs, s) for s in range(20, 30) for rs in (20.0, 40.0, 80.0)]


def test_the_aversive_margin_counts_seeds_and_shows_medians_out_of_order() -> None:
    margin = mav.LAW.checks["P1"].margin
    ordered = [[0.9, 0.6, 0.3]] * 9
    assert margin([*ordered, [0.9, 0.6, 0.3]], {}) == 1
    assert margin([*ordered, [0.9, 0.9, 0.3]], {}) == 0
    assert margin([[0.9, 0.6, 0.3]] * 8 + [[0.1, 0.6, 0.3]] * 2, {}) == -1
    # Nine of ten pairs fall, yet the median rises from 3.5 to 4.49.
    rising = [[i, i - 0.01, i - 0.02] for i in range(9)] + [[-1, 100, 99]]
    assert mav.LAW.checks["P1"].verdict(rising, {})[0] is False
    assert margin(rising, {}) == pytest.approx(-0.99)


@pytest.mark.parametrize("check", ["P1", "A1"])
def test_every_step_between_levels_needs_nine_seeds(check: str) -> None:
    verdict = mav.LAW.checks[check].verdict
    nine, eight = ([[0.9, 0.6, 0.3]] * n + [[0.9, 0.6, 0.7]] * (10 - n) for n in (9, 8))
    assert verdict(nine, {})[0] is True
    assert verdict(eight, {})[0] is False


# --- stored runs ---


@pytest.mark.parametrize(
    ("name", "key"),
    [
        ("fi-scallop", ("ScallopSubject", 3)),
        ("ratio-vs-interval", ("MprSubject", 3, 25, 60, 100, 42)),
        ("aversive-control", ("random", "P1", 0.01, 3)),
    ],
)
def test_a_stored_run_is_read_back_unchanged(name: str, key: tuple) -> None:
    entry = multiverse.LAWS[name]
    run = entry.source(*key)
    assert entry.decode(json.loads(json.dumps(entry.encode(run)))) == run


def test_the_environment_is_fully_reset_between_evaluations() -> None:
    env, policy = av.punished_policy("random", 0.01, 0)
    first = av.run(env, policy, 1000)
    av.run(env, policy, 2000)
    assert astuple(av.run(env, policy, 1000)) == astuple(first)


def test_a_run_holds_one_session_per_evaluation_seed() -> None:
    env, policy = av.punished_policy("random", 0.01, 3)
    expected = tuple(av.run(env, policy, seed) for seed in (1003, 2003, 3003))
    assert len(set(map(str, expected))) == 3
    assert mav.run("random", "P1", 0.01, 3) == expected


def test_a_session_that_stops_short_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    pair = rv.run_pair(rv.poisson(0), reinforcers=5)
    monkeypatch.setattr(mrv, "run_pair", lambda *_: pair)
    with pytest.raises(RuntimeError, match="5 of 60"):
        mrv.run("VirtualSubject", 0, 25, 60, 100, 42)


def test_the_files_that_define_a_run() -> None:
    files = {name: entry.files for name, entry in multiverse.LAWS.items()}
    assert files["fi-scallop"] == ("conftest.py", "test_fi_scallop.py")
    assert files["ratio-vs-interval"] == ("conftest.py", "test_ratio_vs_interval.py")
    assert files["aversive-control"] == ("conftest.py", "test_aversive_control.py")
    for name in ("fi-scallop", "ratio-vs-interval", "aversive-control"):
        assert "def run(" in multiverse.LAWS[name].stamp[0]
    stamp = "".join(multiverse.LAWS["aversive-control"].stamp)
    assert "def run(" in stamp and "(1000, 2000, 3000)" in stamp and "gymnasium" in stamp


def test_the_stamp_changes_the_code_fingerprint() -> None:
    entry = multiverse.LAWS["fi-scallop"]
    changed = replace(entry, stamp=(entry.stamp[0] + "#",))
    assert multiverse.code_fingerprint(changed) != multiverse.code_fingerprint(entry)
