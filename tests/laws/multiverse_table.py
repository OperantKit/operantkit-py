"""Run every grid of ``multiverse.py`` and write its tables into ``docs/*/law-grid.md``.

Run from the package root with the test environment::

    .venv/bin/python tests/laws/multiverse_table.py --runs DIR

``DIR`` keeps the runs and the result file of each law; a later call with
the same directory continues from there. The tables replace the text between
``BEGIN`` and ``END`` in both pages. Subjects and schedules are seeded, so
the command writes the same tables again.

The tables count points and list those where the judgement breaks. The
margins to the thresholds are only in the result files, because thresholds
are not chosen from this grid.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from multiverse import LAWS, code_fingerprint, compute, render  # noqa: E402
from multiverse_grid import Point  # noqa: E402

ROOT = HERE.parents[1]
BEGIN = "<!-- law-grid:begin (written by tests/laws/multiverse_table.py) -->"
END = "<!-- law-grid:end -->"
PAGES = {"en": "docs/en/law-grid.md", "ja": "docs/ja/law-grid.md"}

TEXT: dict[str, dict[str, Any]] = {
    "en": {
        "laws": {
            "fi-scallop": "FI scallop",
            "ratio-vs-interval": "VR versus yoked VI",
            "matching": "Generalized matching",
            "aversive-control": "Punishment and avoidance",
        },
        "all": "all judged checks",
        "held": "**Where the judgement holds.**",
        "held_header": "| Law | Check | Points | Held | Broken | Not computable | Broken by |",
        "broken": "**Where it breaks.**",
        "broken_rows": "Broken points, one row per subject that broke them ({rows} rows)",
        "broken_header": "| Law | Check | Choices | Subject | Value |",
        "none": "{law}: 0 of the {points} points of this grid ({axes}).",
        "axes": "**Which choice moves it.** Points where the judgement holds, with the choice "
        "fixed at each value (bold: the value the law test uses). A choice moves the judgement "
        "when two points that differ only in it are judged differently.",
        "axes_header": "| Law | Choice | Held at each value | Moves the judgement |",
        "moves": {True: "yes", False: "no"},
        "tracked": "**Recorded, not judged.** The strict expected failures of the law tests, and "
        "V2, which `IrtCopyistSubject` is expected to pass, `MprSubject` to fail, and the control "
        "`VirtualSubject` passes too. `q` is the Q-learning agent.",
        "tracked_header": "| Law | Check | Subject | Points | Passed | Failed | Not computable |",
        "some": "Points where a recorded check passed (it does not pass at the others):",
        "sep": ": ",
    },
    "ja": {
        "laws": {
            "fi-scallop": "FI スキャロップ",
            "ratio-vs-interval": "VR とヨークした VI",
            "matching": "一般化マッチング",
            "aversive-control": "罰と回避",
        },
        "all": "判定する検査すべて",
        "held": "**判定が保たれた点。**",
        "held_header": "| 法則 | 検査 | 点 | 保たれた | 裏返った | 計算不能 | 裏返した被験体 |",
        "broken": "**裏返った点。**",
        "broken_rows": "裏返った点。裏返した被験体ごとに 1 行 ({rows} 行)",
        "broken_header": "| 法則 | 検査 | 選択肢 | 被験体 | 値 |",
        "none": "{law}: この格子 ({axes}) の {points} 点では 0 件。",
        "axes": "**結論を動かす選択肢。** 選択肢を各値に固定したときに、判定が保たれた点の数 "
        "(太字は法則の試験が使う値)。その選択肢だけが違う 2 つの点で判定が違えば、判定を動かす選択肢とする。",
        "axes_header": "| 法則 | 選択肢 | 値ごとの保たれた点 | 判定を動かす |",
        "moves": {True: "はい", False: "いいえ"},
        "tracked": "**記録だけで判定しない検査。** 法則の試験が想定内の失敗 (strict xfail) とした検査と、"
        "V2 (`IrtCopyistSubject` は通る見込み、`MprSubject` は落ちる見込みで、対照の "
        "`VirtualSubject` も通る)。`q` は Q 学習のエージェント。",
        "tracked_header": "| 法則 | 検査 | 被験体 | 点 | 通った | 落ちた | 計算不能 |",
        "some": "記録だけの検査が通った点 (ほかの点では通らない):",
        "sep": ": ",
    },
}

Results = dict[str, dict]


def rule(header: str) -> str:
    return "|" + "---|" * (header.count("|") - 1)


def share(yes: int, points: int) -> str:
    """Count and percentage; the percentage is cut, so 100% means every point."""
    return f"{yes}/{points} ({100 * yes // points}%)"


def choices(point: Point, axes: Sequence[str]) -> str:
    return ", ".join(f"`{a}` {point[a]}" for a in axes)


def responsible(check: dict, row: dict) -> list[str]:
    """True subjects that fail and controls that pass."""
    return [s for s in check["true"] if row["subjects"][s]["ok"] is False] + [
        s for s in check["controls"] if row["subjects"][s]["ok"] is True
    ]


def broken_points(data: dict) -> list[tuple[str, Point, str, str]]:
    """Check, point, subject and value of every point where a check is broken."""
    out = {}
    for row in data["points"]:
        for name, check in data["checks"].items():
            judged = row["checks"][name]
            if judged["holds"] is not False:
                continue
            key = (name, *(row["point"][a] for a in check["axes"]))
            out[key] = [
                (name, row["point"], s, judged["subjects"][s]["detail"])
                for s in responsible(check, judged)
            ]
    return [item for items in out.values() for item in items]


def counts_row(law: str, check: str, tally: dict, causes: Counter) -> str:
    points = tally["points"]
    cause = ", ".join(f"`{s}` {n}" for s, n in causes.items()) or "—"
    return (
        f"| {law} | {check} | {points} | {share(tally['held'], points)} "
        f"| {tally['broken']} | {tally['not_computable']} | {cause} |"
    )


def held_table(results: Results, t: dict) -> list[str]:
    lines = [t["held"], "", t["held_header"], rule(t["held_header"])]
    for name, data in results.items():
        law = t["laws"][name]
        # The law's row has no causes: its points are combinations over several checks.
        lines.append(counts_row(law, t["all"], data["summary"]["law"], Counter()))
        for check, tally in data["summary"]["checks"].items():
            causes = Counter(s for c, _, s, _ in broken_points(data) if c == check)
            lines.append(counts_row(law, check, tally, causes))
    return lines


def broken_table(results: Results, t: dict) -> list[str]:
    rows, none = [], []
    for name, data in results.items():
        law = t["laws"][name]
        broken = broken_points(data)
        if not broken:
            axes = ", ".join(f"`{a}`" for a in judged_axes(data))
            points = data["summary"]["law"]["points"]
            none.append("- " + t["none"].format(law=law, points=points, axes=axes))
        rows += [
            f"| {law} | {check} | {choices(point, data['checks'][check]['axes'])} "
            f"| `{subject}` | {value} |"
            for check, point, subject, value in broken
        ]
    table = [
        f"<details><summary>{t['broken_rows'].format(rows=len(rows))}</summary>",
        "",
        t["broken_header"],
        rule(t["broken_header"]),
        *rows,
        "",
        "</details>",
    ]
    return [t["broken"], "", *none, *([""] if none and rows else []), *(table if rows else [])]


def judged_axes(data: dict) -> list[str]:
    judged = {a for check in data["checks"].values() if check["true"] for a in check["axes"]}
    return [a for a in data["axes"] if a in judged]


def axis_tallies(data: dict, axis: str) -> list[tuple[Any, int, int]]:
    """Value, points held and points, over the points the judgement depends on."""
    axes = judged_axes(data)
    rows = {tuple(r["point"][a] for a in axes): r for r in data["points"]}.values()
    out = []
    for value in data["axes"][axis]["values"]:
        at = [r["holds"] for r in rows if r["point"][axis] == value]
        out.append((value, sum(h is True for h in at), len(at)))
    return out


def moves_judgement(data: dict, axis: str) -> bool:
    """Whether two points that differ only in ``axis`` are judged differently."""
    others = [a for a in judged_axes(data) if a != axis]
    seen: dict[tuple, set] = {}
    for row in data["points"]:
        seen.setdefault(tuple(row["point"][a] for a in others), set()).add(row["holds"])
    return any(len(holds) > 1 for holds in seen.values())


def axes_table(results: Results, t: dict) -> list[str]:
    lines = [t["axes"], "", t["axes_header"], rule(t["axes_header"])]
    for name, data in results.items():
        for axis in judged_axes(data):
            current = data["axes"][axis]["current"]
            tallies = axis_tallies(data, axis)
            cells = "; ".join(
                (f"**{value}**" if value == current else f"{value}") + f"{t['sep']}{held}/{n}"
                for value, held, n in tallies
            )
            moves = t["moves"][moves_judgement(data, axis)]
            lines.append(f"| {t['laws'][name]} | `{axis}` | {cells} | {moves} |")
    return lines


def passed_at_some_points(data: dict, check: str, subject: str) -> list[str]:
    """The choices of the points where the subject passes, unless it passes at all of them."""
    axes = data["checks"][check]["axes"]
    ok = {
        choices(r["point"], axes): r["checks"][check]["subjects"][subject]["ok"]
        for r in data["points"]
    }
    passed = [point for point, v in ok.items() if v is True]
    return passed if len(passed) < len(ok) else []


def tracked_table(results: Results, t: dict) -> list[str]:
    lines = [t["tracked"], "", t["tracked_header"], rule(t["tracked_header"])]
    some = []
    for name, data in results.items():
        for check, subjects in data["summary"]["tracked"].items():
            for subject, n in subjects.items():
                lines.append(
                    f"| {t['laws'][name]} | {check} | `{subject}` | {n['points']} "
                    f"| {n['passed']} | {n['failed']} | {n['not_computable']} |"
                )
                some += [
                    f"- {t['laws'][name]}, {check}, `{subject}`{t['sep']}{point}"
                    for point in passed_at_some_points(data, check, subject)
                ]
    return [*lines, "", t["some"], "", *some] if some else lines


TABLES: tuple[Callable[[Results, dict], list[str]], ...] = (
    held_table,
    broken_table,
    axes_table,
    tracked_table,
)


def block(results: Results, lang: str) -> str:
    """The generated part of a page, without the markers."""
    return "\n\n".join("\n".join(table(results, TEXT[lang])) for table in TABLES)


def replace_block(text: str, new: str) -> str:
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError(f"expected one {BEGIN!r} and one {END!r}")
    before, rest = text.split(BEGIN)
    _, after = rest.split(END)
    return f"{before}{BEGIN}\n\n{new}\n\n{END}{after}"


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> None:
    parser = argparse.ArgumentParser(
        description="Run every grid of analysis choices and write the tables of the law-grid pages."
    )
    parser.add_argument("--runs", required=True, type=Path, help="directory for runs and results")
    args = parser.parse_args(argv)
    paths = {lang: root / name for lang, name in PAGES.items()}
    for path in paths.values():  # both pages can take a table before any law runs
        replace_block(path.read_text(encoding="utf-8"), "")
    args.runs.mkdir(parents=True, exist_ok=True)
    codes = {name: code_fingerprint(entry) for name, entry in LAWS.items()}
    results = {}
    for name in LAWS:
        results[name] = compute(name, args.runs / f"{name}.jsonl", codes[name])
        (args.runs / f"{name}.json").write_text(render(results[name]), encoding="utf-8")
    for lang, path in paths.items():
        new = replace_block(path.read_text(encoding="utf-8"), block(results, lang))
        path.write_text(new, encoding="utf-8")
        print(path)


if __name__ == "__main__":
    main()
