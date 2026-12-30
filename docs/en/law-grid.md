# Does a judgement of the law suite depend on the analysis?

:jp: [日本語版](../ja/law-grid.md)

The law tests themselves are in [Law suite](law-suite.md).

The tests in `tests/laws/` fix every analysis choice (how many sessions to pool, how to fit, which seeds) at one value. To see whether a judgement depends on those values, the same judgement is repeated at every combination of several values per choice: a grid, after the multiverse analysis of Steegen et al. (2016). A choice that changes what is measured is left out of a grid (Del Giudice & Gangestad, 2021). The choices, and what is not moved, are described in `tests/laws/multiverse_<law>.py`.

- **Judgement:** at a point, every true subject passes the check and no control passes it. A check is counted once for each combination of the choices that can change it, so checks of one law have different numbers of points.
- **Broken:** a true subject failed or a control passed. *Not computable* means that a measure had no value (for example the logarithm of a zero).
- **Fixed:** the pass/fail thresholds (including the margins that the suite added to published values), the schedules (except the seed of the variable-ratio values, `fh_seed`), and the subjects' parameters are the same at every point and are not chosen from these results.
- **Reading the shares:** a law that holds everywhere holds in this grid, not for every possible analysis, and some values of the grid are not from the literature. The amount of data (`sessions`, `reinforcers`) also changes what a subject that learns has experienced, so where one of these moves the judgement its values are not equivalent, and the share of the law is exploratory.

This command runs every grid and writes the tables below into this page and its Japanese version (the `test` extra must be installed). The runs are seeded, so with the same package versions it writes the same tables again. It keeps the runs in the given directory and continues from there when it is started again:

```bash
python tests/laws/multiverse_table.py --runs /tmp/law-grid
```

<!-- law-grid:begin (written by tests/laws/multiverse_table.py) -->

**Where the judgement holds.**

| Law | Check | Points | Held | Broken | Not computable | Broken by |
|---|---|---|---|---|---|---|
| FI scallop | all judged checks | 108 | 108/108 (100%) | 0 | 0 | — |
| FI scallop | F1 | 36 | 36/36 (100%) | 0 | 0 | — |
| FI scallop | F2 | 6 | 6/6 (100%) | 0 | 0 | — |
| FI scallop | F2aux | 6 | 6/6 (100%) | 0 | 0 | — |
| FI scallop | F3 | 36 | 36/36 (100%) | 0 | 0 | — |
| FI scallop | F4 | 6 | 6/6 (100%) | 0 | 0 | — |
| VR versus yoked VI | all judged checks | 81 | 29/81 (35%) | 52 | 0 | — |
| VR versus yoked VI | V1 | 81 | 29/81 (35%) | 52 | 0 | `IrtCopyistSubject` 7, `MprSubject` 48 |
| Generalized matching | all judged checks | 108 | 104/108 (96%) | 4 | 0 | — |
| Generalized matching | M1 | 108 | 104/108 (96%) | 4 | 0 | `MatchingSubject` 4 |
| Generalized matching | M2 | 54 | 54/54 (100%) | 0 | 0 | — |
| Punishment and avoidance | all judged checks | 9 | 9/9 (100%) | 0 | 0 | — |
| Punishment and avoidance | P1 | 9 | 9/9 (100%) | 0 | 0 | — |

**Where it breaks.**

- FI scallop: 0 of the 108 points of this grid (`min_responses`, `grid`, `averaging`, `first_interval`, `seeds`).
- Punishment and avoidance: 0 of the 9 points of this grid (`eval_seed_offset`, `seeds`).

<details><summary>Broken points, one row per subject that broke them (59 rows)</summary>

| Law | Check | Choices | Subject | Value |
|---|---|---|---|---|
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 0-9 | `IrtCopyistSubject` | 1.463 [1.134, 1.829] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.483 [1.440, 1.515] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 0-9 | `IrtCopyistSubject` | 1.354 [1.150, 2.115] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.480 [1.378, 1.549] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.458 [1.418, 1.494] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.494 [1.430, 1.559] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `IrtCopyistSubject` | 1.405 [1.189, 1.903] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.457 [1.359, 1.529] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.439 [1.395, 1.472] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 42, `seeds` 0-9 | `IrtCopyistSubject` | 1.381 [1.095, 2.093] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.490 [1.409, 1.562] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 0-9 | `IrtCopyistSubject` | 1.428 [1.172, 2.226] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 0-9 | `MprSubject` | 1.482 [1.423, 1.596] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.499 [1.431, 1.551] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.470 [1.386, 1.543] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.455 [1.396, 1.565] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.465 [1.408, 1.517] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.444 [1.361, 1.524] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 42, `seeds` 0-9 | `IrtCopyistSubject` | 1.426 [1.186, 1.707] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 42, `seeds` 10-19 | `MprSubject` | 1.496 [1.429, 1.585] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 0-9 | `MprSubject` | 1.482 [1.449, 1.553] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.477 [1.409, 1.568] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.484 [1.449, 1.578] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.455 [1.424, 1.529] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `IrtCopyistSubject` | 1.497 [1.239, 2.006] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.458 [1.390, 1.543] |
| VR versus yoked VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.465 [1.430, 1.554] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.487 [1.451, 1.530] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.499 [1.428, 1.541] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.466 [1.452, 1.535] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.498 [1.448, 1.574] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.479 [1.406, 1.531] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.457 [1.430, 1.505] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.499 [1.431, 1.527] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.493 [1.435, 1.574] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.489 [1.407, 1.564] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.487 [1.429, 1.520] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.484 [1.417, 1.546] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 0-9 | `MprSubject` | 1.496 [1.455, 1.537] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.491 [1.432, 1.538] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.484 [1.437, 1.518] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.478 [1.418, 1.528] |
| VR versus yoked VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.494 [1.450, 1.530] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.498 [1.473, 1.519] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.485 [1.463, 1.506] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.493 [1.422, 1.545] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.472 [1.451, 1.494] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.496 [1.398, 1.575] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.487 [1.460, 1.528] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.498 [1.424, 1.555] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 42, `seeds` 10-19 | `MprSubject` | 1.496 [1.452, 1.553] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.486 [1.440, 1.544] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.488 [1.451, 1.518] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.476 [1.432, 1.527] |
| VR versus yoked VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.492 [1.447, 1.531] |
| Generalized matching | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` least squares, `seeds` 10-19 | `MatchingSubject` | 0.889 [0.829, 1.013] |
| Generalized matching | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` least squares, `seeds` 20-29 | `MatchingSubject` | 0.925 [0.813, 0.972] |
| Generalized matching | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 10-19 | `MatchingSubject` | 0.888 [0.829, 1.012] |
| Generalized matching | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 20-29 | `MatchingSubject` | 0.925 [0.819, 0.973] |

</details>

**Which choice moves it.** Points where the judgement holds, with the choice fixed at each value (bold: the value the law test uses). A choice moves the judgement when two points that differ only in it are judged differently.

| Law | Choice | Held at each value | Moves the judgement |
|---|---|---|---|
| FI scallop | `min_responses` | 4: 36/36; **8**: 36/36; 12: 36/36 | no |
| FI scallop | `grid` | 100: 36/36; **200**: 36/36; 400: 36/36 | no |
| FI scallop | `averaging` | **median**: 54/54; mean: 54/54 | no |
| FI scallop | `first_interval` | **kept**: 54/54; dropped: 54/54 | no |
| FI scallop | `seeds` | **0-9**: 36/36; 10-19: 36/36; 20-29: 36/36 | no |
| VR versus yoked VI | `reinforcers` | 60: 3/27; **90**: 11/27; 120: 15/27 | yes |
| VR versus yoked VI | `yoked_seed_offset` | **100**: 9/27; 200: 11/27; 300: 9/27 | yes |
| VR versus yoked VI | `fh_seed` | **42**: 18/27; 43: 10/27; 44: 1/27 | yes |
| VR versus yoked VI | `seeds` | **0-9**: 12/27; 10-19: 9/27; 20-29: 8/27 | yes |
| Generalized matching | `pooled` | 3: 32/36; **5**: 36/36; 7: 36/36 | yes |
| Generalized matching | `sessions` | **10**: 32/36; 20: 36/36; 30: 36/36 | yes |
| Generalized matching | `combining` | **ratio of sums**: 50/54; mean of sessions: 54/54 | yes |
| Generalized matching | `fit` | **least squares**: 52/54; Theil-Sen: 52/54 | no |
| Generalized matching | `seeds` | **0-9**: 36/36; 10-19: 34/36; 20-29: 34/36 | yes |
| Punishment and avoidance | `eval_seed_offset` | **1000**: 3/3; 2000: 3/3; 3000: 3/3 | no |
| Punishment and avoidance | `seeds` | **0-9**: 3/3; 10-19: 3/3; 20-29: 3/3 | no |

**Recorded, not judged.** The strict expected failures of the law tests, and V2, which `IrtCopyistSubject` is expected to pass, `MprSubject` to fail, and the control `VirtualSubject` passes too. `q` is the Q-learning agent.

| Law | Check | Subject | Points | Passed | Failed | Not computable |
|---|---|---|---|---|---|---|
| FI scallop | F1 | `MprSubject` | 36 | 0 | 36 | 0 |
| FI scallop | F2 | `MprSubject` | 6 | 0 | 6 | 0 |
| FI scallop | F2aux | `MprSubject` | 6 | 0 | 6 | 0 |
| FI scallop | F3 | `MprSubject` | 36 | 0 | 36 | 0 |
| FI scallop | F4 | `MprSubject` | 6 | 0 | 6 | 0 |
| VR versus yoked VI | V2 | `IrtCopyistSubject` | 81 | 81 | 0 | 0 |
| VR versus yoked VI | V2 | `MprSubject` | 81 | 0 | 81 | 0 |
| VR versus yoked VI | V2 | `VirtualSubject` | 81 | 81 | 0 | 0 |
| VR versus yoked VI | V3 | `IrtCopyistSubject` | 18 | 0 | 18 | 0 |
| VR versus yoked VI | V3 | `MprSubject` | 18 | 0 | 18 | 0 |
| Generalized matching | M1 | `RaCSubject` | 108 | 4 | 104 | 0 |
| Punishment and avoidance | A1 | `q` | 9 | 0 | 9 | 0 |

Points where a recorded check passed (it does not pass at the others):

- Generalized matching, M1, `RaCSubject`: `pooled` 3, `sessions` 30, `combining` ratio of sums, `fit` least squares, `seeds` 0-9
- Generalized matching, M1, `RaCSubject`: `pooled` 3, `sessions` 30, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 0-9
- Generalized matching, M1, `RaCSubject`: `pooled` 7, `sessions` 30, `combining` ratio of sums, `fit` least squares, `seeds` 0-9
- Generalized matching, M1, `RaCSubject`: `pooled` 7, `sessions` 30, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 0-9

<!-- law-grid:end -->

## References

Del Giudice, M., & Gangestad, S. W. (2021). A traveler's guide to the multiverse: Promises, pitfalls, and a framework for the evaluation of analytic decisions. *Advances in Methods and Practices in Psychological Science*, *4*(1). https://doi.org/10.1177/2515245920954925

Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science*, *11*(5), 702–712. https://doi.org/10.1177/1745691616658637
