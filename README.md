# operantkit-py

:jp: [日本語版 README](README.ja.md)

**Experiments on schedules of reinforcement, on your laptop.** One `pip install` gives you everything from running a session to recording it and drawing its cumulative record.

<table>
<tr>
<td align="center"><img src="https://raw.githubusercontent.com/OperantKit/operantkit-py/main/examples/fi_scallop/fi_scallop.png" width="430" alt="Cumulative record on FI 60-s. After each reinforcer the line is flat, then it rises faster and faster until the next one"><br><b>FI scallop</b><br>A pause, then faster and faster</td>
<td align="center"><img src="https://raw.githubusercontent.com/OperantKit/operantkit-py/main/examples/concurrent_vi_matching/concurrent_vi_matching.png" width="300" alt="Scatter plot for concurrent VI VI, with the share of reinforcers across and the share of responses up. Four points lie near the diagonal"><br><b>Matching law</b><br>Choices follow the share of reinforcers</td>
</tr>
</table>

<p align="center"><i>Both come from simulated subjects. One script puts each on your screen.</i></p>

- **No chamber needed to start.** A simulated subject presses the lever.
- **Three commands to a figure.** The expression you write becomes a cumulative record in seconds.
- **Classic experiments included.** The scallop, matching, DRL. Run one, change a condition, run it again.
- **Run a paper from its DOI.** Take a published procedure, run it, and get a verdict on whether the reported pattern appears.
- **The same in the real experiment.** Connect a chamber, and the schedule is written the same way.

```bash
pip install operantkit-py
operantkit-py run --schedule "FI 60-s" --output fi60.txt --exit-reinforcers 5
operantkit-analyze plot fi60.txt -o fi60.png    # cumulative record
```

Python 3.11 or newer. Change `"FI 60-s"` to `"VR 20"` or `"Conc(VI 30-s, VI 60-s, COD=2-s)"`, and you have a different experiment.

## Make the textbook figure yourself

```bash
git clone https://github.com/OperantKit/operantkit-py
cd operantkit-py
python examples/fi_scallop/run.py
```

| Example | What you see | Schedule |
|---|---|---|
| [fi_scallop](examples/fi_scallop/README.md) | A pause after each reinforcer, then faster and faster responding (Ferster & Skinner, 1957) | `FI 60-s` |
| [concurrent_vi_matching](examples/concurrent_vi_matching/README.md) | Responses divide between two keys along with the reinforcers (Herrnstein, 1961) | `Conc(VI 135-s, VI 270-s, COD=1.5-s)` and other pairs |
| [drl_irt](examples/drl_irt/README.md) | Responses space out and the rate falls (Ferster & Skinner, 1957) | `DRL 10-s` |

Each one is a short `run.py`, ready for a class or as the start of your own simulation. The seed is fixed, so every student gets the same log.

## Run a paper from its DOI

```bash
python examples/paper_procedure/run.py --doi 10.1016/j.beproc.2004.08.007
```

This runs `FI30s`, taken from the Method section of Higa and Simm (2004), on a simulated subject and draws the cumulative record. Then it judges whether the reported pattern appeared: responding that speeds up as the interval goes on.

```text
"responses": 640,
"reinforcers": 30,
"matched": true
```

[The papers included, and how they are judged →](examples/paper_procedure/README.md)

## What is inside

One package for each step. They install together, and each works on its own.

| Step | Package | Import name |
|---|---|---|
| Read the expression | [contingency-dsl-py →](https://github.com/OperantKit/contingency-dsl-py) | `contingency_dsl` |
| Decide when to reinforce | [contingency-py →](https://github.com/OperantKit/contingency-py) | `contingency` |
| Keep the state of the session | [experiment-core →](https://github.com/OperantKit/experiment-core) | `experiment_core` |
| Drive the session | [session-runner →](https://github.com/OperantKit/session-runner) | `session_runner` |
| Talk to the device or the simulated subject | [experiment-io →](https://github.com/OperantKit/experiment-io) | `experiment_io` |
| Write and read the log | [session-recorder →](https://github.com/OperantKit/session-recorder) | `session_recorder` |
| Draw and analyze the log | [session-analyzer →](https://github.com/OperantKit/session-analyzer) | `session_analyzer` |
| Do it all from the command line | [operantkit-cli →](https://github.com/OperantKit/operantkit-cli) | `operantkit_cli` |

For a device on a serial port, install `'operantkit-py[hw-serial]'`.

To go further:

- Between an expression and a Method section: [contingency-dsl2procedure →](https://github.com/OperantKit/contingency-dsl2procedure) and [contingency-procedure2dsl →](https://github.com/OperantKit/contingency-procedure2dsl)
- From an AI assistant: [operantkit-mcp →](https://github.com/OperantKit/operantkit-mcp)
- To watch a session while it runs: [session-visualizer →](https://github.com/OperantKit/session-visualizer)

## Reading the results

The subject of each example was written to show the pattern of its experiment. The example shows that the schedule was delivered as written. It does not predict what your animals will do.

Which simulated subject follows which law has been examined law by law. [Law suite →](docs/en/law-suite.md) [Does a judgement depend on the analysis? →](docs/en/law-grid.md) [On the subject? →](docs/en/law-sensitivity.md)

## When the command fails

`operantkit-py` leaves a file with the details. [How to read and report it →](https://github.com/OperantKit/operantkit-cli#when-the-command-fails)

## References

- Ferster, C. B., & Skinner, B. F. (1957). *Schedules of reinforcement*. Appleton-Century-Crofts. https://doi.org/10.1037/10627-000
- Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*(3), 267–272. https://doi.org/10.1901/jeab.1961.4-267
- Higa, J. J., & Simm, L. A. (2004). Interval timing in Siamese fighting fish (*Betta splendens*). *Behavioural Processes*, *67*, 501–509. https://doi.org/10.1016/j.beproc.2004.08.007

MIT License. See [LICENSE](LICENSE).
