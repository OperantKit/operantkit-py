"""Screen the subject parameters of the FI, ratio-versus-interval and punishment laws; write the table into ``docs/*/law-sensitivity.md``.

Run from the package root with the test environment::

    .venv/bin/python tests/laws/sensitivity_table.py --runs DIR [--jobs N]

For each law, ``sensitivity.py`` screens the parameters of the subject model
with elementary effects, at the law's number of trajectories and trajectory
seed 0. ``DIR`` keeps the runs and the result file of each law; a later call
with the same directory continues from there. The table replaces the text
between ``BEGIN`` and ``END`` in both pages. Trajectories and subjects are
seeded, so the command writes the same table again.

A step *flips* the judgement when the check passes at one end of the step
and fails at the other. The judgement of a step is the sign of the margin
that the law test's verdict has (``VERDICT``): for P1 it is the margin that
counts seeds, whose sign is exactly the verdict, while ``mu_star`` and
``sigma`` are those of the continuous margin.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from sensitivity import _laws, compute, render  # noqa: E402

ROOT = HERE.parents[1]
BEGIN = "<!-- law-sensitivity:begin (written by tests/laws/sensitivity_table.py) -->"
END = "<!-- law-sensitivity:end -->"
PAGES = {"en": "docs/en/law-sensitivity.md", "ja": "docs/ja/law-sensitivity.md"}
LAWS = ("fi-scallop", "ratio-vs-interval", "punishment")
TRAJECTORY_SEED = 0
# The output whose sign (negative: failed) is the verdict of a check, when it is not the check's own.
VERDICT = {"P1": "P1_seeds"}

TEXT: dict[str, dict[str, Any]] = {
    "en": {
        "laws": {
            "fi-scallop": "FI scallop",
            "ratio-vs-interval": "Ratio versus yoked interval",
            "punishment": "Punishment intensity",
        },
        "head": "| Law | Check | Parameter | Range (levels) | Current | μ* | σ | Effects used | Steps that flip the judgement |",
        "log": "log",
        "linear": "linear",
        "method": (
            "- {law}: {r} trajectories, {points} points ({distinct} distinct), the law test's"
            " ten seeds at each point. Of the {points} points, {fails} fail {checks}"
            " and {none} have a margin that is not computable."
        ),
    },
    "ja": {
        "laws": {
            "fi-scallop": "FI スキャロップ",
            "ratio-vs-interval": "比率とヨークした時隔",
            "punishment": "罰の強度",
        },
        "head": "| 法則 | 検査 | パラメータ | 範囲 (段) | 今の値 | μ* | σ | 使えた効果 | 判定が裏返った移動 |",
        "log": "対数",
        "linear": "線形",
        "method": (
            "- {law}: 軌跡 {r} 本、点 {points} 個 (異なる点 {distinct} 個)、各点で法則のテストと同じ"
            " 10 個の seed。{points} 個の点のうち、{checks} に落ちた点は {fails} 個、"
            "余裕が計算できない検査がある点は {none} 個。"
        ),
    },
}


def fmt(x: float | None) -> str:
    return "—" if x is None else f"{x:.3g}"


def fails(value: float | None) -> bool | None:
    return None if value is None else value < 0


def flips(data: dict, check: str) -> dict[str, tuple[int, int]]:
    """Per factor: steps whose ends have different verdicts, and steps with both verdicts known."""
    out = {f["name"]: [0, 0] for f in data["factors"]}
    key = VERDICT.get(check, check)
    points = data["points"]
    for p0, p1 in zip(points, points[1:]):
        if p1["trajectory"] != p0["trajectory"]:
            continue
        moved = [n for n in out if p0["point"][n] != p1["point"][n]]
        v0, v1 = fails(p0["outputs"][key]), fails(p1["outputs"][key])
        if len(moved) == 1 and v0 is not None and v1 is not None:
            out[moved[0]][1] += 1
            out[moved[0]][0] += v0 != v1
    return {n: (a, b) for n, (a, b) in out.items()}


def rows(
    name: str, data: dict, judged: Sequence[str], integer: Sequence[str], t: dict
) -> list[str]:
    lines = []
    r = data["method"]["trajectories"]
    for check in judged:
        flipped = flips(data, check)
        for f in data["factors"]:
            s = data["results"][check][f["name"]]
            whole = f["name"] in integer
            levels = ", ".join(str(round(v)) if whole else fmt(v) for v in f["levels"])
            a, b = flipped[f["name"]]
            lines.append(
                f"| {t['laws'][name]} | {check} | `{f['name']}` | {fmt(f['low'])}–{fmt(f['high'])}"
                f" {t[f['scale']]} ({levels}) | {fmt(f['current'])} | {fmt(s['mu_star'])}"
                f" | {fmt(s['sigma'])} | {s['effects']}/{r} | {a}/{b} |"
            )
    return lines


def checks_text(judged: Sequence[str], lang: str) -> str:
    if lang == "en":
        return " or ".join(judged)
    return "・".join(judged) + ("のどれか" if len(judged) > 1 else "")


def method_line(name: str, data: dict, judged: Sequence[str], t: dict, lang: str) -> str:
    keys = [VERDICT.get(c, c) for c in judged]
    failed = sum(any(fails(p["outputs"][k]) for k in keys) for p in data["points"])
    none = sum(any(p["outputs"][k] is None for k in keys) for p in data["points"])
    return t["method"].format(
        law=t["laws"][name],
        r=data["method"]["trajectories"],
        points=data["method"]["points"],
        distinct=data["method"]["distinct_points"],
        fails=failed,
        none=none,
        checks=checks_text(judged, lang),
    )


def block(results: dict[str, dict], lang: str) -> str:
    """The generated part of a page, without the markers."""
    t = TEXT[lang]
    laws = _laws()
    table = [t["head"], "|---|---|---|---|---|---|---|---|---|"]
    notes = []
    for name, data in results.items():
        judged = laws[name].JUDGED
        table += rows(name, data, judged, getattr(laws[name], "INTEGER", ()), t)
        notes.append(method_line(name, data, judged, t, lang))
    return "\n".join(table) + "\n\n" + "\n".join(notes)


def replace_block(text: str, new: str) -> str:
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError(f"expected one {BEGIN!r} and one {END!r}")
    before, rest = text.split(BEGIN)
    _, after = rest.split(END)
    return f"{before}{BEGIN}\n\n{new}\n\n{END}{after}"


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> None:
    parser = argparse.ArgumentParser(
        description="Screen the subject parameters of three laws and write the table into the docs."
    )
    parser.add_argument("--runs", required=True, type=Path, help="directory for runs and results")
    parser.add_argument("--jobs", type=int, default=1, help="model runs at a time")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be >= 1")
    paths = {lang: root / name for lang, name in PAGES.items()}
    for path in paths.values():  # both pages can take the table before any law runs
        replace_block(path.read_text(encoding="utf-8"), "")
    args.runs.mkdir(parents=True, exist_ok=True)
    laws = _laws()
    results = {}
    for name in LAWS:
        results[name] = compute(
            name,
            laws[name].TRAJECTORIES,
            TRAJECTORY_SEED,
            args.runs / f"{name}-runs.jsonl",
            args.jobs,
        )
        (args.runs / f"{name}.json").write_text(render(results[name]), encoding="utf-8")
    for lang, path in paths.items():
        new = replace_block(path.read_text(encoding="utf-8"), block(results, lang))
        path.write_text(new, encoding="utf-8")
        print(path)


if __name__ == "__main__":
    main()
