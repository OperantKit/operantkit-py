"""Which parameters of a law's subject model move the law's judgement: elementary effects screening.

Run from the package root with the test environment::

    .venv/bin/python tests/laws/sensitivity.py --law matching --out matching-sensitivity.json

The law tests run each subject model at one set of parameter values. This
tool moves those values one at a time along random trajectories (the
elementary effects method of Morris, 1991, with the trajectories of
Campolongo et al., 2007) and reports, per output and parameter, the mean of
the elementary effects (``mu``), the mean of their absolute values
(``mu_star``) and their standard deviation (``sigma``). A large ``mu_star``
says the parameter matters; a large ``sigma`` says its effect depends on the
other parameters or is not linear.

Each parameter range is mapped to [0, 1] (on the log scale when the range is
logarithmic) and cut into p = 4 levels; a step is delta = p / (2 (p − 1)) =
2/3 (Saltelli et al., 2008). An effect is the change of the output over a
step divided by the step on that [0, 1] scale: the change over the whole
range if the output were linear in it. A trajectory has k + 1 points for
k parameters, so r trajectories cost r (k + 1) points. The trajectories are
drawn from ``--seed``; with the same seed and code the result is the same.

The outputs are the margins of the law tests (distance to the nearest
threshold, negative: failed), from the same functions and thresholds as
``multiverse.py``. The ranges are this tool's choice and not ranges found in
the literature: a different range can change the ranking. The margins are a
record, not material for choosing thresholds or subject parameters.

``--runs FILE`` keeps every run in ``FILE`` as it finishes; a later call with
the same file continues from there. ``--jobs N`` runs N model runs at a time.

Elementary effect of parameter i, between points x and x + delta e_i::

    EE_i = [Y(x + delta e_i) − Y(x)] / delta
    mu_i = (1/r) sum_j EE_i^j
    mu*_i = (1/r) sum_j |EE_i^j|
    sigma_i^2 = (1/(r − 1)) sum_j (EE_i^j − mu_i)^2

An effect whose output is not computable at either end is dropped; the
result gives the number of effects used.

References
----------
Campolongo, F., Cariboni, J., & Saltelli, A. (2007). An effective screening
    design for sensitivity analysis of large models. *Environmental
    Modelling & Software*, *22*(10), 1509–1518.
    https://doi.org/10.1016/j.envsoft.2006.10.004
Morris, M. D. (1991). Factorial sampling plans for preliminary computational
    experiments. *Technometrics*, *33*(2), 161–174.
    https://doi.org/10.1080/00401706.1991.10484804
Saltelli, A., Ratto, M., Andres, T., Campolongo, F., Cariboni, J., Gatelli,
    D., Saisana, M., & Tarantola, S. (2008). *Global sensitivity analysis:
    The primer*. Wiley. https://doi.org/10.1002/9780470725184
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean, stdev
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

LEVELS = 4
DELTA = LEVELS / (2 * (LEVELS - 1))
STEPS = round(DELTA * (LEVELS - 1))  # delta in grid steps

Point = Mapping[str, float]
Outputs = Mapping[str, float | None]


@dataclass(frozen=True)
class Factor:
    """One parameter: its range, and whether the levels are spaced evenly on a log scale."""

    name: str
    low: float
    high: float
    scale: str = "linear"

    def __post_init__(self) -> None:
        if self.scale not in ("linear", "log"):
            raise ValueError(f"{self.name}: scale must be 'linear' or 'log', got {self.scale!r}")
        if not self.low < self.high:
            raise ValueError(f"{self.name}: need low < high, got {self.low}, {self.high}")
        if self.scale == "log" and self.low <= 0:
            raise ValueError(f"{self.name}: a log range needs low > 0, got {self.low}")

    def values(self) -> tuple[float, ...]:
        """The values of the levels; the ends are ``low`` and ``high`` exactly."""
        out = [self.low]
        for j in range(1, LEVELS - 1):
            u = j / (LEVELS - 1)
            if self.scale == "log":
                out.append(self.low * (self.high / self.low) ** u)
            else:
                out.append(self.low + (self.high - self.low) * u)
        return (*out, self.high)

    def unit(self, value: float) -> float:
        """Position of a level value in [0, 1]."""
        return self.values().index(value) / (LEVELS - 1)


def trajectories(factors: Sequence[Factor], r: int, seed: int) -> list[list[dict[str, float]]]:
    """``r`` trajectories of ``len(factors) + 1`` points; each moves every factor once by delta.

    For each factor, the start is a random level and the move goes up by
    delta from the lower levels and down from the upper ones; the order of
    the moves is random. This is the design of Morris (1991).
    """
    rng = random.Random(seed)
    out = []
    for _ in range(r):
        level = {f.name: rng.randrange(LEVELS) for f in factors}
        order = list(factors)
        rng.shuffle(order)
        path = [{f.name: f.values()[level[f.name]] for f in factors}]
        for f in order:
            j = level[f.name]
            level[f.name] = j + STEPS if j + STEPS < LEVELS else j - STEPS
            path.append({**path[-1], f.name: f.values()[level[f.name]]})
        out.append(path)
    return out


def _stats(effects: Sequence[float]) -> dict[str, Any]:
    if not effects:
        return {"mu": None, "mu_star": None, "sigma": None, "effects": 0}
    return {
        "mu": fmean(effects),
        "mu_star": fmean(abs(e) for e in effects),
        "sigma": stdev(effects) if len(effects) > 1 else None,
        "effects": len(effects),
    }


def effects(
    factors: Sequence[Factor], paths: Sequence[Sequence[Point]], values: Sequence[Sequence[Outputs]]
) -> dict[str, dict[str, list[float]]]:
    """Elementary effects per output and factor; ``values`` follows ``paths`` point by point."""
    out: dict[str, dict[str, list[float]]] = {}
    for path, ys in zip(paths, values):
        for (x0, y0), (x1, y1) in zip(zip(path, ys), zip(path[1:], ys[1:])):
            moved = [f for f in factors if x0[f.name] != x1[f.name]]
            if len(moved) != 1:
                raise ValueError(f"a step must move one factor: {x0} -> {x1}")
            f = moved[0]
            du = f.unit(x1[f.name]) - f.unit(x0[f.name])
            for name in y0:
                per = out.setdefault(name, {g.name: [] for g in factors})
                if y0[name] is not None and y1[name] is not None:
                    per[f.name].append((y1[name] - y0[name]) / du)
    return out


def screen(
    factors: Sequence[Factor],
    model: Callable[[Point], Outputs],
    paths: Sequence[Sequence[Point]],
) -> dict[str, dict[str, dict[str, Any]]]:
    """``mu``, ``mu_star``, ``sigma`` and the number of effects used, per output and factor."""
    values = [[model(x) for x in path] for path in paths]
    return {
        name: {f: _stats(e) for f, e in per.items()}
        for name, per in effects(factors, paths, values).items()
    }


def _laws() -> dict[str, Any]:
    import sensitivity_fi_scallop
    import sensitivity_matching
    import sensitivity_punishment
    import sensitivity_ratio_vs_interval

    return {
        "matching": sensitivity_matching,
        "fi-scallop": sensitivity_fi_scallop,
        "ratio-vs-interval": sensitivity_ratio_vs_interval,
        "punishment": sensitivity_punishment,
    }


def _run(law: str, key: tuple[Any, ...]) -> Any:
    """One model run in a worker process."""
    return _laws()[law].run(*key)


def fill(store: Any, law: str, keys: Sequence[tuple[Any, ...]], jobs: int) -> None:
    """Make the runs of ``keys`` that ``store`` does not have, ``jobs`` at a time."""
    missing = [k for k in dict.fromkeys(keys) if k not in store]
    print(f"{law}: {len(missing)} of {len(set(keys))} runs to make", file=sys.stderr, flush=True)
    if jobs <= 1:
        for n, key in enumerate(missing, 1):
            store(*key)
            print(f"{law} {n}/{len(missing)}", file=sys.stderr, flush=True)
        return
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        futures = {pool.submit(_run, law, key): key for key in missing}
        for n, future in enumerate(as_completed(futures), 1):
            store.put(futures[future], future.result())
            print(f"{law} {n}/{len(missing)}", file=sys.stderr, flush=True)


def compute(law: str, r: int, seed: int, runs: Path | None, jobs: int) -> dict:
    module = _laws()[law]
    from multiverse import code_fingerprint
    from multiverse_grid import RunStore, rounded

    entry = module.ENTRY
    code = code_fingerprint(entry)
    store = RunStore(runs, f"{law} sensitivity", code, module.run, entry.encode, entry.decode)
    paths = trajectories(module.FACTORS, r, seed)
    keys = [module.run_key(x, s) for path in paths for x in path for s in module.SEEDS]
    fill(store, law, keys, jobs)
    if code_fingerprint(entry) != code:
        raise RuntimeError(f"{law}: the code of the runs changed while they were made; run again")

    def model(x: Point) -> Outputs:
        return module.outputs([store(*module.run_key(x, s)) for s in module.SEEDS])

    values = [[model(x) for x in path] for path in paths]
    stats = {
        name: {f: _stats(e) for f, e in per.items()}
        for name, per in effects(module.FACTORS, paths, values).items()
    }
    return {
        "law": law,
        "code": code,
        "method": {
            "design": "elementary effects, trajectories (Morris, 1991)",
            "levels": LEVELS,
            "delta": rounded(DELTA),
            "trajectories": r,
            "trajectory_seed": seed,
            "subject_seeds": list(module.SEEDS),
            "points": len(keys) // len(module.SEEDS),
            "distinct_points": len({module.run_key(x, 0) for path in paths for x in path}),
            "effect_unit": "change of the output per unit of the range scaled to [0, 1]",
        },
        "note": (
            "The ranges are this tool's choice, not ranges from the literature. The margins"
            " are a record, not material for choosing thresholds or subject parameters."
        ),
        "factors": [
            {
                "name": f.name,
                "low": f.low,
                "high": f.high,
                "scale": f.scale,
                "levels": rounded(list(f.values())),
                "current": module.CURRENT[f.name],
            }
            for f in module.FACTORS
        ],
        "outputs": dict(module.OUTPUTS),
        "results": {
            name: {f: {k: rounded(v) for k, v in s.items()} for f, s in per.items()}
            for name, per in stats.items()
        },
        "points": [
            {"trajectory": t, "step": i, "point": rounded_outputs(x), "outputs": rounded_outputs(y)}
            for t, (path, ys) in enumerate(zip(paths, values))
            for i, (x, y) in enumerate(zip(path, ys))
        ],
    }


def rounded_outputs(y: Mapping[str, Any]) -> dict[str, Any]:
    from multiverse_grid import rounded

    return {k: rounded(v) for k, v in y.items()}


def render(data: dict) -> str:
    """JSON with one line per point."""
    head = json.dumps({**data, "points": []}, indent=1, ensure_ascii=False)
    points = ",\n".join(json.dumps(p, ensure_ascii=False) for p in data["points"])
    start, end = head.rsplit("[]", 1)
    return f"{start}[\n{points}\n]{end}\n"


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Screen the subject parameters of a law with elementary effects."
    )
    parser.add_argument("--law", required=True, choices=list(_laws()))
    parser.add_argument("--out", required=True, type=Path, help="result file (JSON)")
    parser.add_argument("--runs", type=Path, help="keep and reuse runs in this file (JSON Lines)")
    parser.add_argument(
        "--trajectories", type=int, help="r (default: the law's TRAJECTORIES, else 10)"
    )
    parser.add_argument("--seed", type=int, default=0, help="seed of the trajectories")
    parser.add_argument("--jobs", type=int, default=1, help="model runs at a time")
    args = parser.parse_args(argv)
    for path in (args.out, args.runs):
        if path is not None and (path.is_dir() or not path.parent.is_dir()):
            parser.error(f"not a file in an existing directory: {path}")
    r = args.trajectories or getattr(_laws()[args.law], "TRAJECTORIES", 10)
    if r < 1 or args.jobs < 1:
        parser.error("--trajectories and --jobs must be >= 1")

    data = compute(args.law, r, args.seed, args.runs, args.jobs)
    args.out.write_text(render(data), encoding="utf-8")
    table = {
        out: {f: (s["mu_star"], s["sigma"]) for f, s in per.items()}
        for out, per in data["results"].items()
    }
    print(json.dumps(table, indent=1))


if __name__ == "__main__":
    main()
