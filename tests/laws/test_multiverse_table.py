"""The law-grid tables count the points of the result files, and both pages agree."""

from __future__ import annotations

import json
import re
from dataclasses import replace
from pathlib import Path

import multiverse
import multiverse_table as mt
import pytest
from multiverse_grid import evaluate
from test_multiverse import CONTROL, RAC, TRUE, plain, toy_check, toy_law, toy_source


def toy_results(source: object = toy_source) -> mt.Results:
    """Law with a judged check C (factor 1: holds, -1: broken, 0: not computable) and a tracked T."""
    law = toy_law(C=toy_check(), T=toy_check(true=(), tracked=(RAC,), controls=()))
    rows = evaluate(law, law.points(), source)
    return {"matching": multiverse.result(law, "code", rows)}


EN, JA = mt.TEXT["en"], mt.TEXT["ja"]


def cells(lines: list[str]) -> list[list[str]]:
    return [[c.strip() for c in x.strip("|").split("|")] for x in lines if x.startswith("| ")]


def test_the_held_table_counts_points_per_law_and_judged_check() -> None:
    # Factor -1 breaks it for all three subjects; factor 0 is not computable.
    causes = f"`{TRUE}` 1, `{RAC}` 1, `{CONTROL}` 1"
    assert cells(mt.held_table(toy_results(), EN))[1:] == [
        ["Generalized matching", "all judged checks", "3", "1/3 (33%)", "1", "1", "—"],
        ["Generalized matching", "C", "3", "1/3 (33%)", "1", "1", causes],
    ]


def test_a_percentage_is_not_rounded_up_to_all_points() -> None:
    assert mt.share(107, 108) == "107/108 (99%)"
    assert mt.share(108, 108) == "108/108 (100%)"


def test_the_broken_table_names_the_choices_and_the_subjects() -> None:
    rows = cells(mt.broken_table(toy_results(), EN))[1:]
    assert rows == [
        ["Generalized matching", "C", "`factor` -1", f"`{TRUE}`", "toy"],
        ["Generalized matching", "C", "`factor` -1", f"`{RAC}`", "toy"],
        ["Generalized matching", "C", "`factor` -1", f"`{CONTROL}`", "toy"],
    ]


def test_a_recorded_check_is_not_broken_when_its_control_passes() -> None:
    recorded = toy_check(true=(), tracked=(RAC,), controls=(CONTROL,))
    law = toy_law(C=toy_check(verdict=lambda v, p: (v[0] * p["factor"] > 0, "")), T=recorded)
    law = replace(law, axes=(replace(law.axes[0], values=(1, -1)), law.axes[1]))
    data = multiverse.result(law, "code", evaluate(law, law.points(), toy_source))
    passes = [r["checks"]["T"]["subjects"][CONTROL]["ok"] for r in data["points"]]
    assert True in passes
    assert mt.broken_points(data) == []


def test_a_law_that_holds_everywhere_is_reported_with_the_size_of_its_grid() -> None:
    law = toy_law(C=toy_check(verdict=lambda v, p: (v[0] * p["factor"] > 0, "")))
    law = replace(law, axes=(replace(law.axes[0], values=(1, 2)), law.axes[1]))
    rows = evaluate(law, law.points(), toy_source)
    results = {"matching": multiverse.result(law, "code", rows)}
    lines = mt.broken_table(results, EN)
    assert lines[-1] == "- Generalized matching: 0 of the 2 points of this grid (`factor`)."
    assert EN["broken_header"] not in lines


def test_the_axes_table_counts_points_at_each_value_and_marks_the_current_one() -> None:
    rows = cells(mt.axes_table(toy_results(), EN))[1:]
    # The axis no check uses is left out.
    assert rows == [
        ["Generalized matching", "`factor`", "**1**: 1/1; -1: 0/1; 0: 0/1", "yes"],
    ]


def test_an_axis_moves_the_judgement_when_single_points_differ_though_the_counts_agree() -> None:
    check = toy_check(
        axes=("factor", "unused"),
        verdict=lambda v, p: (v[0] > 0 and (p["factor"] == 1) == (p["unused"] == "a"), ""),
        measure=lambda runs, p: runs,
    )
    law = toy_law(C=check)
    law = replace(law, axes=(replace(law.axes[0], values=(1, -1)), law.axes[1]))
    rows = evaluate(law, law.points(), toy_source)
    table = cells(mt.axes_table({"matching": multiverse.result(law, "code", rows)}, EN))[1:]
    assert [r[2:] for r in table] == [
        ["**1**: 1/2; -1: 1/2", "yes"],
        ["**a**: 1/2; b: 1/2", "yes"],
    ]


def test_an_axis_that_changes_no_count_does_not_move_the_judgement() -> None:
    law = toy_law(C=toy_check(axes=("factor", "unused")))
    rows = evaluate(law, law.points(), toy_source)
    table = cells(mt.axes_table({"matching": multiverse.result(law, "code", rows)}, EN))[1:]
    assert table[1] == ["Generalized matching", "`unused`", "**a**: 1/3; b: 1/3", "no"]


def test_the_tracked_table() -> None:
    assert cells(mt.tracked_table(toy_results(), EN))[1:] == [
        ["Generalized matching", "T", f"`{RAC}`", "3", "1", "1", "1"],
    ]
    # It passes at one of the three points, which is named.
    assert mt.tracked_table(toy_results(), EN)[-3:] == [
        EN["some"],
        "",
        f"- Generalized matching, T, `{RAC}`: `factor` 1",
    ]


def test_a_tracked_check_that_passes_everywhere_has_no_list_of_points() -> None:
    always = toy_check(
        true=(), tracked=(RAC,), controls=(), measure=lambda r, p: r, verdict=lambda v, p: (True, "")
    )
    law = toy_law(C=toy_check(), T=always)
    rows = evaluate(law, law.points(), toy_source)
    lines = mt.tracked_table({"matching": multiverse.result(law, "code", rows)}, EN)
    assert EN["some"] not in lines


# --- both languages ---


def numbers(text: str) -> list[str]:
    return re.findall(r"\d+(?:\.\d+)?", text)


def test_both_languages_have_the_same_tables() -> None:
    en, ja = (mt.block(toy_results(), lang) for lang in ("en", "ja"))
    assert [len(r) for r in cells(en.split("\n"))] == [len(r) for r in cells(ja.split("\n"))]
    rows = [[numbers("|".join(r)) for r in cells(x.split("\n"))] for x in (en, ja)]
    assert rows[0] == rows[1]


def test_every_law_has_a_name_in_both_languages() -> None:
    for text in mt.TEXT.values():
        assert list(text["laws"]) == list(multiverse.LAWS)


# --- the pages of this package ---


def page_block(lang: str) -> str:
    text = (mt.ROOT / mt.PAGES[lang]).read_text(encoding="utf-8")
    return text.split(mt.BEGIN)[1].split(mt.END)[0]


def test_the_pages_hold_the_same_tables() -> None:
    tables = [
        [numbers("|".join(r)) for r in cells(page_block(lang).split("\n"))]
        for lang in ("en", "ja")
    ]
    assert tables[0] == tables[1]
    assert tables[0]


@pytest.mark.parametrize("lang", ["en", "ja"])
def test_the_page_tables_are_of_the_present_grids(lang: str) -> None:
    # The grids take too long to run here; their size and choices are compared.
    rows = cells(page_block(lang).split("\n"))
    t = mt.TEXT[lang]
    totals = {r[0]: r[2] for r in rows if r[1] == t["all"]}
    points = {
        t["laws"][name]: str(len({e.law.judged_key(p) for p in e.law.points()}))
        for name, e in multiverse.LAWS.items()
    }
    assert totals == points
    values = {
        (r[0], r[1]): [v.split(t["sep"])[0].strip("*") for v in r[2].split("; ")]
        for r in rows
        if r[1].startswith("`")
    }
    for name, entry in multiverse.LAWS.items():
        judged = {a for c in entry.law.checks.values() if c.true for a in c.axes}
        for axis in (a for a in entry.law.axes if a.name in judged):
            assert values[(t["laws"][name], f"`{axis.name}`")] == [str(v) for v in axis.values]


@pytest.mark.parametrize("lang", ["en", "ja"])
def test_the_counts_of_the_page_add_up(lang: str) -> None:
    rows = cells(page_block(lang).split("\n"))
    t = mt.TEXT[lang]
    held = {}
    for r in rows:
        if len(r) == 7 and "/" in r[3]:
            points, broken, missing = int(r[2]), int(r[4]), int(r[5])
            yes, of = map(int, r[3].split(" ")[0].split("/"))
            assert of == points == yes + broken + missing, r
            assert r[3] == mt.share(yes, points)
            if r[1] == t["all"]:
                held[r[0]] = yes
    assert held
    for r in rows:
        if len(r) == 4 and r[1].startswith("`"):
            counts = [v.split(t["sep"])[1].split("/") for v in r[2].split("; ")]
            assert sum(int(yes) for yes, _ in counts) == held[r[0]], r


# --- the command ---


@pytest.fixture
def toy_pages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    entry = multiverse.Entry(toy_law(), toy_source, plain, plain, ())
    monkeypatch.setattr(multiverse, "LAWS", {"matching": entry})
    monkeypatch.setattr(mt, "LAWS", {"matching": entry})
    for name in mt.PAGES.values():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(
            f"# head\n\n{mt.BEGIN}\nold\n{mt.END}\n\ntail\n", encoding="utf-8"
        )
    return tmp_path


def test_the_command_writes_the_same_tables_again(toy_pages: Path) -> None:
    runs = toy_pages / "runs" / "new"
    for _ in range(2):
        mt.main(["--runs", str(runs)], root=toy_pages)
        texts = [(toy_pages / n).read_text(encoding="utf-8") for n in mt.PAGES.values()]
        for text, lang in zip(texts, mt.PAGES, strict=True):
            assert text == (
                f"# head\n\n{mt.BEGIN}\n\n"
                f"{mt.block({'matching': json.loads((runs / 'matching.json').read_text())}, lang)}"
                f"\n\n{mt.END}\n\ntail\n"
            )


def test_a_page_without_markers_is_refused_before_any_run(toy_pages: Path) -> None:
    (toy_pages / mt.PAGES["ja"]).write_text("# no markers\n", encoding="utf-8")
    with pytest.raises(ValueError, match="law-grid"):
        mt.main(["--runs", str(toy_pages / "runs")], root=toy_pages)
    assert not (toy_pages / "runs").exists()
