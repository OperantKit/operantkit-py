# Probabilistic reversal learning

:jp: [日本語版](README.ja.md)

Runs a simple learning model on a reversal procedure used with rats (Bari et al., 2010; Dalton et al., 2016) and reports where its choices go in the same direction as the rats' and where they do not. **Two of the six directions compared appear, and four do not.** The model was not adjusted to change that.

## Run

```bash
pip install operantkit-py "operantkit-contingency-py[gym]"
python examples/probabilistic_reversal/run.py
```

The script needs a contingency-py that has `ProbabilisticReversal` and a session-analyzer that has `analyze_reversals`. If the installed versions do not, install both from <https://github.com/OperantKit>. It writes, next to `run.py`:

- `probabilistic_reversal.csv` — choice, outcome and richer side on each trial of one session (seed 0, last session)
- `probabilistic_reversal.png` — that session, and the choices to criterion over successive reversals

## What runs

**Procedure.** The choice of one operandum is reinforced with probability .8 and of the other with .2. After eight consecutive choices of the richer one, reinforced or not, the two probabilities are exchanged, as often as the criterion is met within a session of 200 trials. This is contingency-py's `ProbabilisticReversal` with a 15-s intertrial interval and no limit on the time to choose, so there are no omissions (Dalton et al. ended a trial after 10 s without a choice). The procedure has no contingency-dsl notation; the schedule is built in Python and run in contingency-py's `ScheduleEnv` instead of session-runner, so there is no OKL log.

**Subject.** The tabular Q-learner of contingency-py (`contingency.envs.tabular.train_q`) with the learning rate (0.1) and exploration rate (0.1) that `tests/laws/` uses. It keeps one value for each operandum and one for not responding. After every step the value of what it did moves a tenth of the way toward the outcome (1 or 0). It takes the highest value, except on a tenth of the steps, when it picks at random. It has no other memory and is not told about reversals. The discount rate is 0 because a trial consists of a single choice.

**Sessions.** Ten subjects (seeds 0 to 9), eleven sessions each, with the values carried over between sessions. Eleven is the mean number of training sessions in Dalton et al. The parameters, the comparisons and the pass mark were set before the first run.

## Result

![One session of 200 trials, and choices to criterion by phase](probabilistic_reversal.png)

| Subject | Reversals per session | Win-stay | Lose-shift |
|---|---|---|---|
| Q-learner | 7.83 | 0.935 | 0.146 |
| Random control | 0.28 | 0.491 | 0.493 |

Win-stay is the proportion of reinforced choices followed by the same choice, and lose-shift the proportion of non-reinforced choices followed by the other one. The last trial of a session has no next choice and is left out. The control picks at random on every step.

Choices to criterion are all choices in a phase that ended in a reversal, the last eight included:

| Phase (0 = initial discrimination, 1 = first reversal) | Choices to criterion (mean) | Sessions |
|---|---|---|
| 0 | 15.8 | 110 |
| 1 | 29.5 | 110 |
| 2 | 26.0 | 110 |
| 3 | 26.4 | 110 |
| 4 | 24.8 | 107 |
| 5 | 25.3 | 100 |
| 6 | 22.9 | 87 |
| 7 | 22.3 | 67 |
| 8 | 20.1 | 41 |
| 9 | 20.4 | 17 |
| 10 | 17.5 | 2 |

Do not read the fall over phases 4 to 10 as learning: only sessions that reversed quickly reach the late phases, so they are a selected group. No published value is compared with this table.

### Compared with the rats

A direction counts as present when it appears in at least 9 of the 10 subjects (one-sided sign test, p = .011), the rule used in `tests/laws/`. "A" is the value expected to be larger.

| Direction reported for rats | Present? | A | B | Subjects with A > B | A < B | Random control, A > B |
|---|---|---|---|---|---|---|
| Repeating a choice is more likely after a reinforcer (A) than without one (B) [1] | yes | 0.935 | 0.854 | 10 | 0 | 1 |
| Win-stay is higher after correct (A) than after incorrect choices (B) [1] | **no** | 0.931 | 0.944 | 3 | 7 | 5 |
| Lose-shift is higher after incorrect (A) than after correct choices (B) [1] | **no, opposite** | 0.138 | 0.202 | 0 | 10 | 7 |
| More reversals per session with certain outcomes, 1 and 0 (A), than with .8 and .2 (B) [2] | yes | 10.427 | 7.827 | 10 | 0 | 0 |
| More perseverative errors after the first reversal of a session (A) than after later ones (B) [3] | **no** (8 of 10) | 14.545 | 12.110 | 8 | 2 | 0 |
| More reversals in the last five sessions (A) than in the first five (B) [4] | **no** (8 of 10) | 8.020 | 7.480 | 8 | 2 | 5 |

1. Dalton et al. (2016), control sessions. The rats repeated a reinforced correct choice 70% of the time and a reinforced incorrect one 65%, and shifted after a non-reinforced correct choice 48% of the time and after an incorrect one 53%. The directions are read from these means; the article gives no test of the differences.
2. Dalton et al. (2016), a comparison between separate groups of rats.
3. Dalton et al. (2016) mention this for rats that completed more reversals, as a reason for their analysis, without giving values.
4. Bari et al. (2010), seven sessions after surgery, lesioned and sham-operated rats together. The rats had been trained before; the model starts untrained.

The control's zeros mean "no comparison" rather than "opposite": it never completed two reversals in a session, and its choices do not depend on the outcomes, so its two conditions of [2] give the same sessions.

The levels differ as well. The model shifts after 15% of its non-reinforced choices, the rats after about half. The model completes about eight reversals in 200 trials; Dalton et al. trained their rats until they made more than three.

A possible account of the opposite lose-shift result, which this example does not test: most incorrect choices of the model come right after a reversal, when the value of that side is still high, so one missing reinforcer rarely changes the choice.

`tests/test_probabilistic_reversal.py` runs the script twice and checks that the output is the same and matches these tables, that the sides reverse after exactly eight choices of the richer side in a row, and that the random control does not follow the outcomes. It does not require any of the six directions to be present.

## Sources

- Bari, A., Theobald, D. E., Caprioli, D., Mar, A. C., Aidoo-Micah, A., Dalley, J. W., & Robbins, T. W. (2010). Serotonin modulates sensitivity to reward and negative feedback in a probabilistic reversal learning task in rats. *Neuropsychopharmacology*, *35*(6), 1290–1301. https://doi.org/10.1038/npp.2009.233
- Dalton, G. L., Wang, N. Y., Phillips, A. G., & Floresco, S. B. (2016). Multifaceted contributions by different regions of the orbitofrontal and medial prefrontal cortex to probabilistic reversal learning. *Journal of Neuroscience*, *36*(6), 1996–2006. https://doi.org/10.1523/JNEUROSCI.3366-15.2016
