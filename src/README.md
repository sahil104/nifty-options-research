# src — four runnable modules

Everything here runs off `data/` and finishes in about a second. No broker connection, no
credentials, no network.

| Module | Reproduces | Output |
|---|---|---|
| `straddle_accuracy.py` | Findings #2 and #3 — the premium is ~10% rich, and the long side does not pay | Full statistics, with a self-check against the published figures |
| `mirror_decomposition.py` | Finding #11 — the calendar "edge" is a directional bet | The symmetric / antisymmetric split for every complete offset pair |
| `block_bootstrap.py` | Findings #7 and #8 — p5 is quotable, the worst year is not, block length matters | Block sweep, convergence table, support bounds |
| `validate_monitor.py` | Rule set R2–R7 — the harness itself, on simulated data with known ground truth | Null world (must reject) and signal world (must accept) |
| `make_figures.py` | Every chart in `docs/assets/` | Six PNGs |

```bash
pip install -r requirements.txt
python src/straddle_accuracy.py
python src/mirror_decomposition.py
python src/block_bootstrap.py
python src/validate_monitor.py
python src/make_figures.py
python -m pytest tests -q
```

## Two conventions used throughout

**Self-checks.** The three analysis modules carry the published figures as constants and raise
if the bundled data stops reproducing them. A number in the prose and a number in the data
cannot drift apart silently.

**Simulated is labelled.** `validate_monitor.py` runs on simulated series because it is testing
the harness against a case where the right answer is known. It says so in the first line of its
output. It makes no claim about the market; the real application is in `06-proof/`.
