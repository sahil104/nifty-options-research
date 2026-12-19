# Systematic short-premium on NIFTY and SENSEX

Hi. My name is Sahil Talwar and I am an enthusiast of options trading in Indian equity market. 
I have over last several months worked on analyzing this market in depth and untangle edge from
being paid for taking risk. This is a summarization of my findings. A lot of this summarization
is done using Deepseek v4 Flash, my current LLM agent and this is still a work in progress.

Most importantly, NONE OF THIS SHOULD BE CONSIDERED AS FINANCIAL ADVICE. Derivatives are risky
instrument which contains considerable leverage and multiple risks which can cause immense financial
losses. The content of this repo should in no way be considered ideas to be traded on but rather a 
research into Indian equity index options, namely NSE Nifty50 and BSE SENSEX.

What follows is a seven-stage research programme into whether a systematic short-volatility program on
Indian index options has an edge that survives honest out-of-sample testing — and what that
edge costs in the tail.

**This is a record of measurement, not a record of returns.** It shows how a strategy is built from first 
principles thinking. It starts by testing the basis of any short volatility trade - implied volatility being
higher than realized volatility. 

It then moves to design side, where several parameters of a strategy are defined and finalized. Some of these are selected through parameter sweep and some are selected on discretion.

Once the parameters are selected, the next section covers risk definition. A naked short straddle has 
theoretically unlimited risk. To make the risk parameters defined, we evaluate hedges by first pricing
them and then evaluating the best width based on two parameters - margin and value at risk.

The final section covers backtests. These cover standard backtest metrics for returns and drawdown, 
bootstrapping of both returns and risk parameters as well as some mental arithmetic on tail risks.

---

## The question

Index options in India are among the most heavily traded derivative contracts in the world.
The tempting trade is structural: implied volatility usually sits above subsequent realised
volatility, so selling straddles should earn a premium. That argument is old, well known,
and therefore mostly arbitraged.

So the question this project actually asks is narrower:

> Given roughly eight years of one-minute option and spot data, can a short-premium program
> be shown to earn more than its risk — **and can that claim be distinguished from a
> backtest that was tuned until it looked good?**

The second half of that sentence is the harder one. With 400–500 expiries, one market and
one regime, a search over enough parameter grids will always produce something that looks
excellent. Most of the work in this repository is not strategy design. It is building the
apparatus needed to tell the difference.

---

## Why the work is ordered the way it is

Each stage exists because the stage before it produced an answer that could not yet be
trusted. That is the structure of the project, and the reason it reads as a sequence rather
than a list of studies.

| Stage | The question it had to settle | Why it comes at this point |
|---|---|---|
| **1. Measurement** | Can the price series be trusted at all? | A P&L computed on a tape that silently stops ten minutes before the close is not a P&L. |
| **2. Pricing** | Is the premium actually rich, and by how much? | This sets the size of the prize before any strategy is designed. If it is 2%, nothing downstream matters. |
| **3. Design** | What exactly is the book, and which of its parameters came from a sweep versus from judgement? | An unjustified parameter is an unrecorded optimisation, and it will not survive a review. |
| **4. Protection** | What does the tail cost? | A premium that is 10% rich is one gap away from being a large loss. The hedge must be priced, not assumed. |
| **5. Portfolio** | Does one account earn more than one book? | A single thin edge is not a business. Book G uses the account for 40% of the week — other books can use the rest. |
| **6. Proof** | Which of these results is real? | Every parameter was chosen while looking at the same data. This stage is the attempt to break its own conclusions. |
| **7. Execution** | How does the system actually run — and how do you know it ran the way the backtest says? | An edge you cannot execute, monitor and audit is not an edge — it is a hypothesis with a server bill. |

---

## What the evidence says

Every figure below is traced to a named script and sample size. "Status" uses the
vocabulary of the project's own validation protocol: **holds** (survived its pre-registered
test), **holds (in-sample)** (measured on the full sample, not yet confirmed out of sample),
**not significant** (right direction, insufficient evidence), **refuted** (tested and
failed), **method** (a finding about how to measure, not about the market).

| # | Finding | Evidence | Status |
|---|---|---|---|
| 1 | Exchange cash prints are unreliable at the close; the spot tape stops 10 minutes early from Oct 2026. Rebuilding the close from put–call parity reproduces the true spot to ≤0.2 points. | 10 complete CAS sessions; 11-strike chain consistency check | holds |
| 2 | The 09:25 ATM straddle is roughly 10% rich: realised absolute move is 90.4% of the premium paid. | 152 NIFTY expiries, 2024-01-04 → 2026-11-23 (SENSEX: 93.2 over 130) | not significant |
| 3 | The long side does not pay: a long straddle to the close loses 1,697 points over 152 expiries, but at t = −1.37 that loss is not distinguishable from zero. | same 152 expiries | not significant |
| 4 | The exit clock is a flat surface between 09:30 and 11:30, on the one book where it was swept. Choosing 10:00 over 12:00 is not a decision the data supports. | one book, 8 exit clocks × 397 expiries; Sharpe 1.61–1.68; max \|t\| = 1.04 | not significant |
| 5 | The stop-fill convention changes the eight-year result by 73.5% — more than any strategy parameter. | ₹23.9L at next-bar-open vs ₹41.5L at the trigger price | **method** |
| 6 | Five books with an overlap gate: ₹23.86L gross over 1,343 book-campaigns, max drawdown ₹90,128, 81% of 84 months positive, largest single expiry 2.4% of total P&L. | 2020-01-02 → 2026-12-08, 1 lot per book | holds (in-sample) |
| 7 | The 5th percentile of the Monte Carlo is stable from ~10,000 iterations; the "worst simulated year" is not, and moved from +₹81k to −₹97k across runs. | 12,000 → 400,000 synthetic years; weekly moving-block bootstrap | **method** |
| 8 | Block length is an unjustified choice with a 32% effect on the 5th percentile. Reporting p5 without stating the block length is over-precision. | blocks 1 → 26 weeks, 8 seeds each | **method** |
| 9 | For a short-vol book, the Gaussian Kelly shortcut overstates position size 2.3× (2.09× vs 0.92×). The shape of the distribution sets the size, not the Sharpe. | composite distribution fitted on 348 campaigns | holds |
| 10 | Three regime filters that looked strong in development produced nothing out of sample. Development t = −5.00 → confirmation t = +0.00. | 256 development windows → 139 confirmation windows | refuted |
| 11 | The "calendar spread edge" is not structural. Splitting the P&L into symmetric and antisymmetric parts shows the calendar itself loses ₹1.42L; a directional bet contributes +₹11.2L of the +₹9.8L total. | offset sweep, 2024-05 → 2026-09, 117 campaigns | refuted (reinterpreted) |
| 12 | The "expiry-day drift" was a data artefact. Correctly defined, the down-rate is 50.5–50.6% — a coin flip — not the 56.4% first reported. | 95 monthly-era + 344 Thursday-era sessions | refuted |
| 13 | Broker quota is not the binding constraint on a normal day: 3,361 calls on the busiest session measured, peaking at 19.7% of the hourly limit. The risk is a fast poll loop, not the strategy. | full-session HTTP-layer meter, 2026-11-12 | holds |

---

## Four things that looked convincing and were not

These are summarised in one line each here, and in detail in [`06-proof`](06-proof/).
They are the reason the project has a validation protocol rather than a parameter file.

1. **Three volatility regime filters.** Fitted on 2019–2023 spot data, they produced
   t-statistics of −4.8, −3.6 and −5.0 in development. Applied once, blind, to 2024–2026,
   they produced −0.40, −1.54 and +0.00 — and every one of them *reduced* total P&L. A
   randomly generated monitor of the same kind reached t = −3.86 out of sample. The real
   monitors did worse than noise.
2. **The calendar spread.** A positive offset earned money in every year of the sample. The
   mirror decomposition showed why: at ±2 strikes the symmetric (calendar) component is
   −₹1.42L and the directional component is +₹11.2L. Turn off the directional exposure and
   the strategy loses. It was a delta bet wearing a calendar's clothes.
3. **The expiry-day down-drift.** Initially measured at 56.4% on an options-store subset.
   The 15-year test had been conditioned on "the next day is a Thursday", which was only
   true for part of the sample. Correctly defined across three expiry eras, the rate is
   50.5–50.6% with z ≈ +0.1.
4. **Reactive loss caps on the single-name short.** A premium stop fired once in three
   years, and made P&L, the worst campaign *and* the drawdown all worse, because a gap
   jumps straight past the trigger. The only cap that caught the disaster (1% of notional)
   fired in 10 of 29 campaigns and cost about six times what it saved.

---

## What is in this repository

```
01-measurement/     Can the data be trusted? Expiry calendar eras, tape gaps, quote quality
02-pricing/         Is the premium rich? Implied vs realised, the Straddle Accuracy Index
03-design/          Which window, which exit, which stop — and what actually drives the P&L
04-protection/      Hedge width, cost curves, and the size of the tail
05-portfolio/       One book vs the stack: return, drawdown, margin
06-proof/           The validation protocol, and the four results it killed
07-execution/        Stage 7 — private submodule: execution stack and controls

GLOSSARY.md         Leg, tranche, campaign, book, wing, DTE, gate — defined once
src/                Four self-contained analytical modules, runnable in seconds
data/               Small derived datasets (aggregates only — no raw exchange data)
docs/               Charts, and the GitHub Pages landing page
```

If the vocabulary is unfamiliar, [`GLOSSARY.md`](GLOSSARY.md) is one page and is enough to
read every stage document.

---

## Reading order

**If you have five minutes.** The table above, then [`06-proof/README.md`](06-proof/README.md).
The protocol and the four refutations are the most informative part of the work.

**If you have twenty minutes.** Add [`02-pricing/README.md`](02-pricing/README.md) for the
size of the prize, and [`05-portfolio/README.md`](05-portfolio/README.md) for what a second
book does to the same account.

**If you want to check the work.** Run the modules:

```bash
pip install -r requirements.txt
python src/straddle_accuracy.py     # recomputes finding #2 and #3 from data/
python src/mirror_decomposition.py  # recomputes finding #11
python src/block_bootstrap.py       # reproduces the block-length sensitivity in #7 and #8
python src/validate_monitor.py      # the dev/confirm/negative-control harness behind #10
python -m pytest tests -q
```

Each module prints the numbers quoted in the text, and each states what it cannot tell you.

---

## Scope and provenance

- **Time span.** 2019-02-21 → 2026-12-08 for the options store; 2011 → 2026 for index spot.
- **Instruments.** NIFTY and SENSEX index options. No single stocks in this repository's
  headline results.
- **Costs.** Gross of brokerage throughout, with cost shown separately. Measured all-in cost
  on the execution account was ≈₹4.25 per order, which is a known and deliberate omission,
  not an oversight.
- **Deliberately excluded.** Raw exchange tick and minute data (redistribution is
  restricted), account identifiers, capital figures, margin balances, broker credentials,
  and the exact deployed entry/exit clock table of any live book. What remains is derived
  aggregate data — enough to check a statistic, not enough to reconstruct a position.
- **Stage 7 is private.** The execution stack and its controls are kept in a private
  sub-repository, linked from [`07-execution/`](https://github.com/sahil104/nifty-options-execution).
  Everything else in this repository is public.

Charts in [`docs/`](docs/) are generated by [`src/make_figures.py`](src/make_figures.py)
from the bundled data, so every figure in this repository can be regenerated.

---

## One sentence of conclusion

Across the parts of the program that survived testing, the measurable edge is small — a few
percent of premium per campaign, against a tail that a single overnight gap can make several
times larger than the annual base edge. The work that is worth showing is not that number.
It is the machinery that stopped the wrong numbers from being believed.

---

*Work by [@sahil104](https://github.com/sahil104). Code MIT-licensed; the derived datasets
and written analysis are shared for review and are not investment advice.*
