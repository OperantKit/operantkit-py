# Does a judgement of the law suite depend on the subject?

:jp: [日本語版](../ja/law-sensitivity.md)

The law tests themselves are in [Law suite](law-suite.md), and the analysis choices in [Law grid](law-grid.md).

The law tests also fix the parameters of each subject model at one value. The table below screens those parameters with the elementary effects method (Morris, 1991), on the trajectories of Campolongo et al. (2007): along each random trajectory one parameter moves at a time by two thirds of its range (four levels per range), and the change of a check's margin (the distance to its threshold, the smallest over the ten seeds; negative: failed) is divided by that step. μ* is the mean of the absolute changes and σ their standard deviation, in margin per whole range: a large μ* says the parameter moves the margin, a large σ says its effect depends on the other parameters or is not linear. The parameters, their ranges and what is not moved are described in `tests/laws/sensitivity_<law>.py`.

- **Ranges:** none is from the literature. They are half to twice the value the test uses, or the range that the test's docstring says was tried. Another range can change the ranking.
- **Flips:** a step flips the judgement when the check passes at one end of the step and fails at the other. Steps where a margin was not computable are left out (*Effects used*).
- **Fixed:** the thresholds and the subjects' values in the tests are not chosen from these results. Where a parameter flips a judgement, whether to change anything is a separate decision.
- **Trajectories:** each law is screened with ten. Campolongo et al. (2007) call 10 to 20 the usual low sample size. Ten do not settle the order of the parameters of P1: three of its four μ* are close to each other. μ* and σ of P1 are those of a continuous margin whose sign is the verdict (described in `tests/laws/sensitivity_punishment.py`); its flips use the verdict itself.

This command screens the three laws (about 58 minutes of CPU, most of it P1) and writes the table below into this page and its Japanese version. Trajectories and subjects are seeded, so with the same package versions it writes the same table again. It keeps the runs in the given directory and continues from there when it is started again. The generalized matching law is screened by `python tests/laws/sensitivity.py --law matching --out <file>` (about 23 minutes of CPU) and is not in this table.

```bash
python tests/laws/sensitivity_table.py --runs /tmp/law-sensitivity --jobs 4
```

<!-- law-sensitivity:begin (written by tests/laws/sensitivity_table.py) -->

| Law | Check | Parameter | Range (levels) | Current | μ* | σ | Effects used | Steps that flip the judgement |
|---|---|---|---|---|---|---|---|---|
| FI scallop | F1 | `max_rate_hz` | 1–4 log (1, 1.59, 2.52, 4) | 2 | 0.00937 | 0.00796 | 10/10 | 0/10 |
| FI scallop | F1 | `exponent` | 2–8 log (2, 3.17, 5.04, 8) | 4 | 0.159 | 0.0524 | 10/10 | 5/10 |
| FI scallop | F1 | `cv` | 0.15–0.6 log (0.15, 0.238, 0.378, 0.6) | 0.3 | 0.0109 | 0.00956 | 10/10 | 0/10 |
| FI scallop | F2 | `max_rate_hz` | 1–4 log (1, 1.59, 2.52, 4) | 2 | 0.24 | 0.127 | 10/10 | 4/10 |
| FI scallop | F2 | `exponent` | 2–8 log (2, 3.17, 5.04, 8) | 4 | 0.157 | 0.111 | 10/10 | 5/10 |
| FI scallop | F2 | `cv` | 0.15–0.6 log (0.15, 0.238, 0.378, 0.6) | 0.3 | 0.125 | 0.112 | 10/10 | 3/10 |
| FI scallop | F2aux | `max_rate_hz` | 1–4 log (1, 1.59, 2.52, 4) | 2 | 3.93 | 3.09 | 7/10 | 0/7 |
| FI scallop | F2aux | `exponent` | 2–8 log (2, 3.17, 5.04, 8) | 4 | 5.86 | 2.14 | 4/10 | 0/4 |
| FI scallop | F2aux | `cv` | 0.15–0.6 log (0.15, 0.238, 0.378, 0.6) | 0.3 | 2.17 | 2.01 | 6/10 | 0/6 |
| FI scallop | F3 | `max_rate_hz` | 1–4 log (1, 1.59, 2.52, 4) | 2 | 0.0271 | 0.0185 | 9/10 | 0/9 |
| FI scallop | F3 | `exponent` | 2–8 log (2, 3.17, 5.04, 8) | 4 | 0.252 | 0.0506 | 9/10 | 5/9 |
| FI scallop | F3 | `cv` | 0.15–0.6 log (0.15, 0.238, 0.378, 0.6) | 0.3 | 0.0143 | 0.0222 | 8/10 | 0/8 |
| FI scallop | F4 | `max_rate_hz` | 1–4 log (1, 1.59, 2.52, 4) | 2 | 0.15 | 0.474 | 10/10 | 0/10 |
| FI scallop | F4 | `exponent` | 2–8 log (2, 3.17, 5.04, 8) | 4 | 0 | 0 | 10/10 | 0/10 |
| FI scallop | F4 | `cv` | 0.15–0.6 log (0.15, 0.238, 0.378, 0.6) | 0.3 | 0.15 | 0.474 | 10/10 | 0/10 |
| Ratio versus yoked interval | V1 | `pool_size` | 5–200 log (5, 17, 58, 200) | 70 | 1.63 | 1.43 | 10/10 | 5/10 |
| Ratio versus yoked interval | V1 | `cv` | 0.1–0.5 log (0.1, 0.171, 0.292, 0.5) | 0.2 | 2.36 | 2.1 | 10/10 | 0/10 |
| Ratio versus yoked interval | V1 | `initial_rate_hz` | 0.5–2 log (0.5, 0.794, 1.26, 2) | 1 | 0 | 0 | 10/10 | 0/10 |
| Punishment intensity | P1 | `alpha` | 0.05–0.2 log (0.05, 0.0794, 0.126, 0.2) | 0.1 | 0.0904 | 0.167 | 10/10 | 5/10 |
| Punishment intensity | P1 | `one_minus_gamma` | 0.025–0.1 log (0.025, 0.0397, 0.063, 0.1) | 0.05 | 0.0867 | 0.102 | 10/10 | 5/10 |
| Punishment intensity | P1 | `epsilon` | 0.05–0.2 log (0.05, 0.0794, 0.126, 0.2) | 0.1 | 0.0927 | 0.122 | 10/10 | 4/10 |
| Punishment intensity | P1 | `episodes` | 50–200 log (50, 79, 126, 200) | 100 | 0.13 | 0.186 | 10/10 | 6/10 |

- FI scallop: 10 trajectories, 40 points (33 distinct), the law test's ten seeds at each point. Of the 40 points, 32 fail F1 or F2 or F2aux or F3 or F4 and 13 have a margin that is not computable.
- Ratio versus yoked interval: 10 trajectories, 40 points (33 distinct), the law test's ten seeds at each point. Of the 40 points, 7 fail V1 and 0 have a margin that is not computable.
- Punishment intensity: 10 trajectories, 50 points (44 distinct), the law test's ten seeds at each point. Of the 50 points, 18 fail P1 and 0 have a margin that is not computable.

<!-- law-sensitivity:end -->

## References

Campolongo, F., Cariboni, J., & Saltelli, A. (2007). An effective screening design for sensitivity analysis of large models. *Environmental Modelling & Software*, *22*(10), 1509–1518. https://doi.org/10.1016/j.envsoft.2006.10.004

Morris, M. D. (1991). Factorial sampling plans for preliminary computational experiments. *Technometrics*, *33*(2), 161–174. https://doi.org/10.1080/00401706.1991.10484804
