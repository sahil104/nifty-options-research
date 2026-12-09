# Stage 6 — Proof: which of these results is real?

This is the stage that matters. Everything before it produced numbers. This one tries to
destroy them.

The starting position is uncomfortable and was written down before the tests were run:

> One session produced well over **40 distinct tests on 138 campaigns** — offset sweeps,
> entry/exit grids, four Monte Carlo variants, eleven move-distribution scenarios, three
> regime monitors, each alone and in combination. At that rate something *will* look good by
> chance. The default assumption must be that a promising result is fitting noise, and the
> burden of proof is on the result.

The full rulebook is in [`VALIDATION_PROTOCOL.md`](VALIDATION_PROTOCOL.md). This page
summarises it and then shows it being used four times.

---

## 6.1 The protocol in one table

| Rule | Requirement |
|---|---|
| R0 | Assume a promising result is noise. The sample is 138 campaigns, one market, one regime. |
| R1 | Label every number **exploratory** or **confirmatory**. Only confirmatory numbers may size a position. |
| R2 | Fix the development/confirmation split **before** looking. Here: 2019–2023 spot only to develop, 2024–2026 to confirm. |
| R3 | Pre-register the threshold as a **raw value**, then freeze it. Changing it after seeing confirmation makes the result exploratory. |
| R4 | Cap the fire rate to 10–40%. A monitor that fires 70% of the time is a redefinition of the strategy. |
| R5 | Run a **negative control** every time. A result inside the noise distribution is noise. |
| R6 | Report the search size. "The best of 15" is a different claim from "this one". |
| R7 | Clear the **economic** bar: the excluded set must be negative, not merely below average. |
| R8 | No look-ahead. Lag every rolling statistic by one window and **assert** the gap is positive. |
| R9 | Concentration check: top-1 above 25% of P&L means it is one trade, not a trend. |
| R10 | Sign agreement across halves. An effect in one half only is noise. |
| R11 | Write the falsification condition in advance, and make it observable. |
| R12 | Freeze the configuration. Any change needs a reason that is not "it backtests better". |
| R13 | Prefer the estimator that cannot be talked into a story. |
| R14 | Sweep the free parameter. A real effect is broad; noise is spiky. |
| R15 | Ask whether the target has memory before hunting for a predictor. |

Two of these rules were written after they caught a real bug. R8 exists because two
look-ahead features had already been found — one at z = −27 and one at z = −5.5 — and the
working heuristic is that **a |t| or |z| above about 5 in a market-prediction screen is a bug
until proven otherwise**. R15 exists because most of the directional work would have been
avoidable: the target itself has a lag-1 autocorrelation of −0.104, so there was nothing to
forecast.

---

## 6.2 Case 1 — three regime filters that died out of sample

**Claim under test.** Volatility conditions predict when the strategy will work, so a monitor
can filter out bad weeks.

**Design.** Development: 2019-02-06 → 2024-01-01, 256 weekly-era windows, **spot only** — no
option P&L exists in that period, so there was nothing to peek at. Confirmation: 2024-01-04 →
2026-09-15, 139 windows. The threshold was fitted on development by maximising |t| subject to
a 10–40% fire-rate band, frozen as a raw value, and applied **once**.

### Step 1 — Development. These look excellent.

| Monitor | Frozen threshold | Fire rate | Forward down-rate | t |
|---|---|---|---|---|
| sd of the 29h move, trailing 12 windows | 1.2914 | 27.0% | 42.0% | **−4.84** |
| P(\|move\| > 1.2%) | 33.33 | 16.4% | 40.7% | −3.64 |
| mean \|move\| | 1.0580 | 25.0% | 41.3% | **−5.00** |

Development unconditional forward down-rate: 49.6%. That is real separation.

### Step 2 — Confirmation. Gone.

| Monitor | Fire rate | Forward down-rate | t | Sign |
|---|---|---|---|---|
| sd | 20.1% | 55.4% | **−0.40** | yes |
| big | 13.7% | 52.5% | **−1.54** | yes |
| absmean | 12.2% | 56.0% | **+0.00** | no |

Confirmation unconditional down-rate: 56.0%. The monitors now fire on *better than average*
weeks.

### Step 3 — The economic bar. All three fail.

| Monitor | Weeks skipped | Expected P&L of the skipped weeks | Total kept | vs baseline |
|---|---|---|---|---|
| sd > 1.2914 | 27 | **+₹586** | ₹737,765 | **−₹15,822** |
| big > 33.33 | 18 | **+₹7,599** | ₹616,801 | **−₹136,786** |
| absmean > 1.058 | 16 | +₹2,895 | ₹707,263 | −₹46,324 |

Baseline: +₹5,501 per campaign, ₹753,587 total. Every frozen monitor **lowers** the total.
The strongest one skips the *best* weeks.

### Step 4 — Negative control. The real monitors lose to noise.

173 admissible random monitors were put through the same procedure. The confirmation-t null
distribution has a 5th percentile of **−3.86**, a median of +0.09 and a 95th percentile of
+2.50. The three real monitors sit at the **52.6th, 66.5th and 50.9th percentiles** — dead
centre. A random monitor reaches t = −3.86 out of sample; the best real one reaches −1.54.

### Why it looked good, and the specific mechanism

The thresholds first used (1.25 and 28.0) had been chosen **while looking at 2024–2026**. The
development fit chose 1.2914 and 33.33. A five-point change in the `big` threshold drops the
fire rate from 32.4% to 13.7% and flips the skipped set from −₹1,633 to +₹7,599.

**A result that flips on a small threshold change is threshold-fitting.** That single sentence
is the most transferable output of this repository.

### Standing conclusion

No filter for this strategy has survived honest validation. The strategy stands on its own
clustered t of +1.97 across 138 campaigns — below the conventional 2.0 bar. Nothing is sized
on a monitor from this thread, and any future filter must run through the same harness before
use.

---

## 6.3 Case 2 — the "calendar edge" that was a directional bet

**Claim under test.** A calendar spread sold at a positive offset to the money has a
structural edge: the near option decays faster than the far one.

**What the sweep showed.** Every positive offset made money in every year of the sample, and
every negative offset lost. That pattern is too clean to be a coincidence, and too clean to be
a calendar.

| Offset (strikes) | Net P&L | Mean | Win rate | t |
|---|---|---|---|---|
| −8 | −₹387,434 | −7,749 | 36.0% | −0.95 |
| −4 | −₹1,483,298 | −14,833 | 36.0% | **−2.60** |
| −2 | −₹1,264,823 | −11,095 | 40.4% | **−2.78** |
| −1 | −₹869,909 | −7,631 | 36.0% | −2.76 |
| **0** | **−₹126,907** | −1,104 | 47.0% | −0.65 |
| +1 | +₹568,597 | +4,860 | 65.0% | +2.23 |
| **+2** | **+₹980,625** | +8,381 | 62.4% | +2.68 |
| +3 | +₹1,121,491 | +9,668 | 59.5% | +2.49 |
| +8 | +₹325,955 | +2,810 | 61.2% | +0.66 |

The critical test is the **mirror decomposition**. If the effect were structural, a position
at $+k$ and a position at $-k$ should mirror each other. They do not — $P(+k) + P(-k)$ is
negative for *every* $k$, ranging from −₹61k to −₹420k. So split the P&L:

$$
\underbrace{\frac{P(+k) + P(-k)}{2}}_{\text{symmetric: the calendar structure}}
\qquad
\underbrace{\frac{P(+k) - P(-k)}{2}}_{\text{antisymmetric: a directional bet}}
$$

At $k = 2$:

| Component | Value | Per campaign |
|---|---|---|
| Symmetric (the calendar itself) | **−₹142,099** | −₹1,214 |
| Antisymmetric (the direction) | **+₹1,122,724** | +₹9,596 |

The calendar structure **loses money**. About 110% of the profit comes from the directional
component. Cross-check: at offset 0 — delta-neutral by construction — the P&L is −₹126,907,
which is almost exactly the structural component. Switch off the directional exposure and the
edge disappears.

### The mechanism, confirmed on the sleeves

| Offset | Near-sleeve units | Far-sleeve units | Net | Realised slope (₹/pt) | corr(P&L, move) |
|---|---|---|---|---|---|
| −6 | **+1.74** | −1.48 | +0.26 | +308 | +0.884 |
| −2 | +1.35 | −1.17 | +0.19 | +157 | +0.746 |
| **0** | **+1.00** | **−1.00** | **0.00** | +33 | +0.381 |
| +2 | +0.66 | −0.83 | −0.18 | −73 | −0.535 |
| +6 | **+0.24** | −0.54 | −0.30 | −179 | −0.838 |

The near sleeve is always long and the far sleeve always short; the offset **resizes** them,
it can never flip a sleeve's sign. At offset 0 both are exactly ±1.00 and the net delta is
exactly zero — and that configuration loses. So the offset's only job is to manufacture a net
delta. Sensitivities: $d(\text{near})/d(\text{offset}) = -0.136$ units per strike,
$d(\text{far})/d(\text{offset}) = +0.080$. The near sleeve moves 7.3× across the range, the
far sleeve 2.7×, which is why the direction of the offset is the whole mechanism.

### What the honest verdict sounds like

- The shape is stable across halves (Pearson r = +0.815, sign agreement 82%), and picking the
  first half's best offset achieved **97.5% of the second half's oracle**.
- But the edge **decayed** for every positive offset: +2 went from +₹11,263 (t = +2.42) to
  +₹5,548 (t = +1.32).
- The same structure **failed on SENSEX** (t = +0.51, with a sign-flipping zigzag across
  offsets). A different market did not confirm it.
- The profit requires a 29-hour window to close lower more often than higher: 56.9–58% on
  n = 141, sign p = 0.028 — **marginal, and one test among many.**

Correct framing: *a directional strategy, whose direction happened to be right in every year
of this sample, wrapped in a calendar structure that by itself loses money.* The calendar is
not the edge. The direction is, and the direction is unproven.

---

## 6.4 Case 3 — the expiry drift that was a calendar bug

Summarised in [`01-measurement`](../01-measurement/README.md) §1.1. The 15-year test had been
conditioned on "the next day is a Thursday", which held only from Feb 2019. Correctly defined
per era, the down-rate is 50.5–50.6% with z ≈ +0.2 rather than the 56.4% first reported.

**Why this belongs in the proof stage and not the data stage:** the bug was not in the data.
It was in the reasoning — a conditioning set that was *observed* rather than *defined*.

## 6.5 Case 4 — the risk control that made the risk worse

Summarised in [`04-protection`](../04-protection/README.md) §4.4. A premium stop fired once in
three years and improved the tail, the worst campaign *and* the total in the wrong direction,
because a gap jumps past the trigger. The only rule that worked cost six times what it saved.

The methodological point: a control can be tested as if it were a strategy, and it can *fail*
that test. "We added a stop" is not a risk statement until the stop is swept.

---

## 6.6 What the protocol changed in practice

| Before | After |
|---|---|
| Report the best parameter from a grid | Report the whole grid, and treat an isolated spike as noise unless it sits on a plateau |
| Compare filtered vs unfiltered total | Check whether the *excluded* set is negative |
| Trust a t-statistic from a chosen threshold | Freeze the threshold on development data and run a negative control |
| Quote the worst Monte Carlo year | Quote the 5th percentile, with the block length stated |
| Size from the Sharpe ratio | Size from the shape of the distribution, on a λ-sensitivity curve |
| Report a result to the rupee | Report it as a range, with the assumption that moves it named |
| Ask "does this signal work?" | First ask "does the target have any memory?" |

The cost of this discipline is that almost nothing survives it. Of the four candidates examined
here, all four failed. That is the finding, and pretending otherwise would have been the
expensive option.

---

## Read the rulebook

[`VALIDATION_PROTOCOL.md`](VALIDATION_PROTOCOL.md) — sixteen rules, written to be applied
before the fact, including the falsification conditions for the strategy itself.

**Sources.** `Nifty Backtest/VALIDATION_PROTOCOL.md`, `oos_monitor_validation.py`,
`offset_sign_stability.py`, `offset_flip_probability.py`, `expiry_calendar_eras.py`,
`drift_long_history.py`, `backtest_iv_short_stops.py`, `monitor_impact.py`,
`edge_direction_regime.py`.
