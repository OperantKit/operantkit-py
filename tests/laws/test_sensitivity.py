"""The elementary effects screening of ``sensitivity.py``, on functions with known answers.

No subject model is run here (a full screening of the matching law takes
about twenty minutes of CPU).
"""

from __future__ import annotations

import math

import pytest
from sensitivity import DELTA, LEVELS, Factor, screen, trajectories
from sensitivity import _laws as sensitivity_laws
from sensitivity_matching import CURRENT, FACTORS, run_key


def unit(factors: tuple[Factor, ...], point: dict[str, float]) -> list[float]:
    return [f.unit(point[f.name]) for f in factors]


LINEAR = (
    Factor("a", 0.0, 3.0, "linear"),
    Factor("b", 10.0, 20.0, "linear"),
    Factor("c", 1.0, 100.0, "log"),
)


def test_levels_and_step_follow_the_textbook_choice() -> None:
    # p = 4 levels, delta = p / (2 (p - 1)) = 2/3 (Saltelli et al., 2008).
    assert LEVELS == 4
    assert DELTA == pytest.approx(2 / 3)
    assert LINEAR[0].values() == pytest.approx((0.0, 1.0, 2.0, 3.0))
    assert LINEAR[2].values() == pytest.approx((1.0, 100 ** (1 / 3), 100 ** (2 / 3), 100.0))


def test_each_trajectory_moves_every_factor_once_by_delta() -> None:
    paths = trajectories(LINEAR, 20, seed=3)
    assert len(paths) == 20
    for path in paths:
        assert len(path) == len(LINEAR) + 1
        moved = []
        for before, after in zip(path, path[1:]):
            diff = [
                (f.name, u1 - u0)
                for f, u0, u1 in zip(LINEAR, unit(LINEAR, before), unit(LINEAR, after))
                if not math.isclose(u0, u1, abs_tol=1e-12)
            ]
            assert len(diff) == 1
            assert abs(diff[0][1]) == pytest.approx(DELTA)
            moved.append(diff[0][0])
        assert sorted(moved) == sorted(f.name for f in LINEAR)
        for point in path:
            for f in LINEAR:
                assert point[f.name] in f.values()


def test_same_seed_same_trajectories_other_seed_others() -> None:
    assert trajectories(LINEAR, 5, seed=1) == trajectories(LINEAR, 5, seed=1)
    assert trajectories(LINEAR, 5, seed=1) != trajectories(LINEAR, 5, seed=2)


def test_linear_function_mu_star_is_the_coefficient_times_the_range() -> None:
    # Y = 2 a - 0.5 b + 3 log10(c): over the unit range the effects are constant:
    # 2 * 3, -0.5 * 10 and 3 * 2 (log10 of 1..100 spans 2).
    def model(point: dict[str, float]) -> dict[str, float | None]:
        return {"y": 2 * point["a"] - 0.5 * point["b"] + 3 * math.log10(point["c"])}

    result = screen(LINEAR, model, trajectories(LINEAR, 10, seed=0))
    y = result["y"]
    for name, coef in (("a", 6.0), ("b", -5.0), ("c", 6.0)):
        assert y[name]["mu"] == pytest.approx(coef)
        assert y[name]["mu_star"] == pytest.approx(abs(coef))
        assert y[name]["sigma"] == pytest.approx(0.0, abs=1e-9)
        assert y[name]["effects"] == 10


def test_interaction_shows_as_sigma() -> None:
    # Y = a * b on the unit scale: the effect of a is the level of b, which varies.
    factors = LINEAR[:2]

    def model(point: dict[str, float]) -> dict[str, float | None]:
        ua, ub = unit(factors, point)
        return {"y": ua * ub}

    paths = trajectories(factors, 10, seed=0)
    y = screen(factors, model, paths)["y"]
    for name in ("a", "b"):
        assert 0.0 <= y[name]["mu_star"] <= 1.0
        assert y[name]["sigma"] > 0.0


def test_uncomputable_points_drop_their_effects() -> None:
    def model(point: dict[str, float]) -> dict[str, float | None]:
        return {"y": None if point["a"] == 3.0 else point["b"]}

    paths = trajectories(LINEAR, 10, seed=0)
    y = screen(LINEAR, model, paths)["y"]
    touches_a3 = sum(any(p["a"] == 3.0 for p in path) for path in paths)
    assert 0 < touches_a3 < 10
    # Every trajectory that visits a = 3 loses the effects of the steps next to that point.
    assert y["a"]["effects"] == 10 - touches_a3
    assert y["b"]["mu_star"] == pytest.approx(10.0)
    assert y["c"]["mu_star"] == pytest.approx(0.0)


def test_sigma_needs_two_effects() -> None:
    def model(point: dict[str, float]) -> dict[str, float | None]:
        return {"y": point["a"]}

    y = screen(LINEAR, model, trajectories(LINEAR, 1, seed=0))["y"]
    assert y["a"]["mu_star"] == pytest.approx(3.0)
    assert y["a"]["sigma"] is None


def test_matching_factors_contain_the_values_the_law_test_uses() -> None:
    assert [f.name for f in FACTORS] == ["rate_hz", "stay", "learning_rate", "step_size", "floor"]
    for f in FACTORS:
        assert f.low <= CURRENT[f.name] <= f.high
    assert run_key({f.name: f.values()[0] for f in FACTORS}, 3)[0] == 3


@pytest.mark.parametrize("law", ["fi-scallop", "ratio-vs-interval", "punishment"])
def test_other_laws_contain_the_values_the_law_tests_use(law: str) -> None:
    module = sensitivity_laws()[law]
    for f in module.FACTORS:
        assert f.low <= module.CURRENT[f.name] <= f.high, f.name
    assert set(module.CURRENT) == {f.name for f in module.FACTORS}
    assert module.TRAJECTORIES >= 3


def test_integer_factors_are_rounded_before_the_run() -> None:
    from sensitivity_punishment import as_arguments as punishment_arguments
    from sensitivity_ratio_vs_interval import as_arguments as pair_arguments

    pair = pair_arguments(17.099759466766972, 0.2, 1.0)
    assert pair["pool_size"] == 17 and isinstance(pair["pool_size"], int)
    learner = punishment_arguments(0.1, 0.05, 0.1, 79.37005259840998)
    assert learner["episodes"] == 79 and isinstance(learner["episodes"], int)
    assert learner["gamma"] == pytest.approx(0.95)


SEEDS_10 = range(10)


def levels_of(diffs: list[list[float]]) -> list[list[float]]:
    """Per seed, suppression ratios that fall by ``diffs`` from 0.9 (weakest first)."""
    out = []
    for i in SEEDS_10:
        row = [0.9]
        for step in diffs:
            row.append(row[-1] - step[i])
        out.append(row)
    return out


@pytest.mark.parametrize(
    "diffs",
    [
        [[0.1] * 10, [0.05] * 10],  # every seed falls: passes
        [[-0.02] + [0.1] * 9, [0.05] * 10],  # one seed rises: passes (9 of 10)
        [[-0.02, -0.01] + [0.1] * 8, [0.05] * 10],  # two rise: fails
        [[0.1] * 10, [0.0] + [0.05] * 9],  # a tie does not count as falling: passes
        [[0.1] * 10, [0.0, 0.0] + [0.05] * 8],  # two ties: fails
        [[0.1] * 10, [-0.3] * 5 + [0.01] * 5],  # 5 of 10: fails
    ],
)
def test_continuous_p1_margin_has_the_sign_of_the_judgement(diffs: list[list[float]]) -> None:
    from multiverse_aversive_control import by_level
    from sensitivity_punishment import continuous_margin
    from test_aversive_control import judge_suppression

    values = levels_of(diffs)
    ok, _ = judge_suppression(by_level(values))
    assert (continuous_margin(values) > 0) == ok


def test_continuous_p1_margin_is_the_smallest_step() -> None:
    from sensitivity_punishment import continuous_margin

    # second smallest difference 0.04 at the second step; medians fall by 0.1 and 0.05.
    values = levels_of([[0.1] * 10, [-0.01, 0.04] + [0.05] * 8])
    assert continuous_margin(values) == pytest.approx(0.04)


def test_table_counts_a_flip_when_the_verdict_differs_across_a_step() -> None:
    from sensitivity_table import flips

    def point(t: int, a: float, b: float, y: float | None) -> dict:
        return {"trajectory": t, "point": {"a": a, "b": b}, "outputs": {"Y": y}}

    data = {
        "factors": [{"name": "a"}, {"name": "b"}],
        "points": [
            point(0, 0.0, 0.0, 0.5),
            point(0, 1.0, 0.0, -0.1),  # a moves: pass -> fail
            point(0, 1.0, 1.0, -0.2),  # b moves: fail -> fail
            point(1, 0.0, 0.0, -0.3),  # a new trajectory: no step from the last point
            point(1, 0.0, 1.0, None),  # b moves: not computable, left out
        ],
    }
    assert flips(data, "Y") == {"a": (1, 1), "b": (0, 1)}
