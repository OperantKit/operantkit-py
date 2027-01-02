# Examples: classic experiments

:jp: [日本語版](README.ja.md)

Each example reproduces the behavioral pattern of a classic experiment with a virtual subject, using only the public OperantKit pipeline: a contingency-dsl string, the contingency-py schedule it compiles to, session-runner, experiment-io's `drive()`, and an OKL v1 log analyzed by session-analyzer. Only the subject is specific to each example; it receives the reinforcers the schedule delivers and knows nothing about the schedule itself.

## Run

```bash
pip install operantkit-py
python examples/<name>/run.py
```

Each `run.py` runs without arguments and writes its OKL log and figures next to itself. Session time is simulated, so a run takes seconds, and a fixed seed reproduces the OKL log byte for byte. The subjects are in experiment-io; if the installed experiment-io does not provide them, install it from <https://github.com/OperantKit/experiment-io>. `tests/test_examples.py` runs every example and checks its pattern.

`probabilistic_reversal` is the exception to the above: its procedure has no DSL notation, so it runs a contingency-py schedule in `ScheduleEnv` with that package's Q-learner, writes a CSV file instead of an OKL log, and has its own test file. Its subject was not written to reproduce the pattern.

## Examples

| Example | Experiment | Primary source | DSL | Command | Figures |
|---|---|---|---|---|---|
| [fi_scallop](fi_scallop/README.md) | Fixed-interval scallop: a pause after each reinforcer, then accelerating responding | Ferster & Skinner (1957) | `FI 60-s` | `python examples/fi_scallop/run.py` | Cumulative record |
| [concurrent_vi_matching](concurrent_vi_matching/README.md) | Matching on concurrent VI VI: relative responses track relative reinforcement | Herrnstein (1961) | `Conc(VI 180-s, VI 180-s, COD=1.5-s)` and three more pairs | `python examples/concurrent_vi_matching/run.py` | Relative responses against relative reinforcement, with the diagonal |
| [drl_irt](drl_irt/README.md) | Differential reinforcement of low rate: IRTs lengthen and the rate falls | Ferster & Skinner (1957) | `DRL 10-s` | `python examples/drl_irt/run.py` | IRT histograms (first and last 600 s); IRT-coded cumulative record |
| [paper_procedure](paper_procedure/README.md) | A published procedure run from its DOI and judged against the paper's qualitative pattern | Higa & Simm (2004) and four more papers | `FI30s` (extracted from the paper's Method); `FR5`, `FR40`, `VI108s`, `Conc(VI1min, VI3min)` for the others | `python examples/paper_procedure/run.py --doi 10.1016/j.beproc.2004.08.007` | Cumulative record |
| [probabilistic_reversal](probabilistic_reversal/README.md) | Probabilistic reversal learning: which directions found in rats a simple Q-learner shows, and which it does not | Bari et al. (2010); Dalton et al. (2016) | none (`ProbabilisticReversal` in Python) | `python examples/probabilistic_reversal/run.py` | Choices in one session; choices to criterion by reversal |

## Sources

- Bari, A., Theobald, D. E., Caprioli, D., Mar, A. C., Aidoo-Micah, A., Dalley, J. W., & Robbins, T. W. (2010). Serotonin modulates sensitivity to reward and negative feedback in a probabilistic reversal learning task in rats. *Neuropsychopharmacology*, *35*(6), 1290–1301. https://doi.org/10.1038/npp.2009.233
- Dalton, G. L., Wang, N. Y., Phillips, A. G., & Floresco, S. B. (2016). Multifaceted contributions by different regions of the orbitofrontal and medial prefrontal cortex to probabilistic reversal learning. *Journal of Neuroscience*, *36*(6), 1996–2006. https://doi.org/10.1523/JNEUROSCI.3366-15.2016
- Ferster, C. B., & Skinner, B. F. (1957). *Schedules of reinforcement*. Appleton-Century-Crofts. https://doi.org/10.1037/10627-000
- Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*(3), 267–272. https://doi.org/10.1901/jeab.1961.4-267
- Higa, J. J., & Simm, L. A. (2004). Interval timing in Siamese fighting fish (*Betta splendens*). *Behavioural Processes*, *67*, 501–509. https://doi.org/10.1016/j.beproc.2004.08.007
