# Stage 5 — Combination and sizing: does adding books help, and how much can the method be trusted?

One thin edge is not a business. Several weakly correlated thin edges might be. This stage
does three things: imposes an explicit overlap gate between books, recombines their P&L
histories by moving-block bootstrap, and then attacks its own answer.

The last part is the substantive one. The first version of this analysis produced a Sharpe of
2.97. What follows explains why that number should not be read as a forecast.

---

## 5.1 The gate: an explicit rule for who gets the margin

Books are ranked, and a book may not take a leg whose holding window overlaps a live claim by
a book of higher **or equal** priority. The rule exists because margin and correlated
exposure are finite, and without a rule the allocation is decided by whichever cron job fires
first.

### What the gate costs and buys

| | Gross P&L | Max drawdown |
|---|---|---|
| Every book standalone (no gate) | ₹27.15L | ₹98,009 |
| Gated (as deployed) | ₹23.86L | ₹90,128 |
| Change | **−12.1%** | **−8.0%** |

2020-01-02 → 2026-12-08, 1,343 book-campaigns, 1 lot per book, gross of brokerage.

The honest reading: the gate gives up one rupee of gross profit for roughly two-thirds of a
rupee of drawdown. That is defensible but not obviously correct, and it is stated as a
trade-off rather than a win.

### The gate does something less obvious, and worse

Blocking legs by *calendar overlap* is not the same as blocking them by *risk*. The gate is
not index-scoped, so SENSEX claims block NIFTY books:

| Effect | Count |
|---|---|
| Legs of the DTE-2 NIFTY book blocked by the SENSEX DTE-1 book | 318 |
| Legs of the SENSEX DTE-1 book blocked by the NIFTY DTE-0 book (2024 Friday-expiry era) | 230 |
| Book A's 2025 P&L: standalone vs gated | ₹116,981 → **−₹16** |

That last row is the important one. A book that tests well standalone can be **silently
switched off for a year** by a priority rule that was never designed with its calendar in
mind, and the only symptom is a flat P&L line. This is recorded as a defect in the gate
design, not as a property of the strategy.

### Concentration check

A result that is one trade is not a trend. For the gated stack:

| Measure | Value |
|---|---|
| Largest single expiry's share of total P&L | 2.4% |
| Top three expiries' share | 6.7% |
| Months positive | 81% of 84 |

Passes comfortably, which is exactly the check that several earlier candidates in this project
failed.

## 5.2 Resampling: the design that survived three failed attempts

Three earlier Monte Carlo implementations rebuilt the strategy's stop and repair logic from
Black–Scholes and never reproduced the real engine: the modelled stop rate was 50.6% vs a
documented 55.8%; repairs per campaign 2.01 vs 1.30; one book came out 1.8× too profitable
and another with the wrong sign. Two bugs were caught by a tie-out gate — a double credit on
a stopped leg worth about ₹5,400 per campaign, and a lot size applied twice (a 65× error).

The conclusion is recorded in the code: **the overlay is already implemented and validated in
the backtest engine, so consume its output rather than re-deriving it.** The working design
resamples the *real per-campaign P&L series*:

| Design choice | Rule | Reason |
|---|---|---|
| Unit of resampling | a **week**, not a trade | Trades within a week share one market move. |
| Block bootstrap | 8-week blocks, 7 blocks per year | Preserves short-horizon dependence. |
| Cross-book linking | the **same 52 time slots** index all books | Keeps within-week correlation intact. |
| Iterations | 12,000 synthetic years | Enough for a stable 5th percentile. |

**Tie-out against the underlying books** (the proof the pipeline is right):

| Book | Series length | Mean per campaign | Sharpe (MC) | Sharpe (documented) |
|---|---|---|---|---|
| Positional two-night | 354 | ₹1,281 | 1.40 | 1.66 |
| NIFTY repair | 399 | ₹1,191 | 1.66 | 1.61 |
| SENSEX repair | 126 | ₹1,126 | 1.47 | 1.50 |

They agree on two of three books. The two Sharpe columns use different estimators — the
Monte Carlo figure is computed on annual sums, the documented figure on the per-campaign
mean and standard deviation scaled by $\sqrt{52}$ — so they should not be compared with each
other directly, only used as a check that neither has gone badly wrong.

### The result, and then the problem with it

| | Mean per year | Sharpe | 5th-percentile year | P(loss year) |
|---|---|---|---|---|
| Two books | ₹163,659 | 1.97 | ₹31,604 | 1.9% |
| Three books, SENSEX doubled | **₹278,312 (+70%)** | **2.97** | **₹129,032 (4×)** | **0.0%** |

The tail improvement is the point — doubling the SENSEX book roughly quadruples the 5th
percentile. But two properties of the method undercut the headline:

**The 5th percentile is stable; the worst year is not.**

| Iterations | Mean | p5 | Worst simulated year |
|---|---|---|---|
| 100 | ₹293,095 | ₹128,597 | **+₹80,621** |
| 1,000 | ₹282,702 | ₹129,356 | **+₹6,257** |
| 10,000 | ₹278,036 | ₹126,182 | **−₹27,098** |
| 100,000 | ₹277,965 | ₹126,548 | **−₹96,674** |
| 400,000 | ₹278,124 | ₹126,365 | **−₹66,291** |

Quote p5. Do not quote "worst simulated year" — it is a sample record, not a risk measure,
and it moved by ₹177,000 across runs of the same model.

**Block length is an unjustified choice with a 32% effect.**

| Block (weeks) | Mean | p5 | sd |
|---|---|---|---|
| 1 (iid) | ₹270,957 | ₹101,186 | ₹102,660 |
| 2 | ₹271,161 | ₹125,522 | ₹88,259 |
| 4 | ₹274,858 | ₹129,083 | ₹88,711 |
| **8 (used)** | ₹278,373 | **₹126,879** | ₹94,226 |
| 13 | ₹279,378 | ₹107,470 | ₹106,168 |
| 26 | ₹277,480 | ₹98,032 | ₹110,872 |

p5 varies by about ₹400 across seeds, so the spread is real, not simulation noise. The
dispersion dips at 2–4 weeks and rises again at 13–26, which says weekly P&L mean-reverts at
short horizons but persists at the quarterly horizon. If that persistence is real, a block of
13–26 weeks is more defensible and the p5 is ₹20–30k *too optimistic*. The correct reporting
form is therefore **"p5 of ₹1.0–1.3 lakh, block length stated"**, never a figure to the rupee.

**The distribution has a hard ceiling.** With 126 weeks and 8-week blocks, the best
conceivable synthetic year is ₹838,147 and the worst is −₹225,522. No run length escapes
that support. So "how bad can it get" is answered *by the observed data only* — if the future
can be worse than the observed past, this tool cannot say by how much. That limitation is a
property of every bootstrap, and stating it is part of reporting the number.

**And synthetic years are more redundant than real ones.** A typical synthetic year touches a
median of 44 distinct weeks out of 52 — about 34% of the tape, with as few as 21 distinct
weeks in some draws. The resampled distribution is therefore narrower than the real one.

## 5.3 The uncomfortable part: the 2.97 Sharpe is in-sample

Two facts sit behind that number:

- The SENSEX book's real annual Sharpe has run 1.15 / 1.94 / 1.13 (2024 / 2025 / 2026). It
  has **no high-volatility history at all** — it was earned at implied volatility around
  0.11–0.12, against 0.17–0.18 in 2020 and 2022.
- The NIFTY books do span that range, and their annual Sharpe is not stable: one goes to
  **−0.28 in 2022** while the other reaches 3.28 in the same year.

So the portfolio result assumes the SENSEX book behaves like the NIFTY book under stress, and
that assumption is untested. Two analysis choices were rejected for exactly this reason:

- **Do not linearly rescale P&L by volatility.** The edge is roughly
  $\sigma \times (\text{credit} - \text{move})$, so scaling by $\sigma$ scales the profit too,
  and every higher-volatility regime comes out flattering. The approach was tried and
  discarded.
- **Do not compare a full-history Sharpe with a common-window Sharpe.** The full 401-week
  history gives 1.95 → 2.15 only because the SENSEX book is zero for 275 of those weeks. That
  is a conservative floor, not a fair comparison.

## 5.4 Sizing: why the Sharpe does not decide the size

Kelly sizing on the composite distribution produces a number that is not usable as a target,
and the reason is instructive.

| Input | Mean per year | p5 | Sharpe | f* |
|---|---|---|---|---|
| The book as observed in backtest only | ₹133,920 | +₹32,230 | 2.08 | **> 6×** |
| Current regime + real gap tail | ₹39,443 | −₹224,478 | 0.29 | **0.83–0.92×** |
| Full history, every gap repriced | ₹47,449 | −₹291,487 | 0.31 | 0.70× |

The first row is the size of the error you get by not knowing that the cushion has thinned.
The composite distribution is a two-piece object: a bootstrapped body plus Poisson jumps with
λ = 0.45/yr drawn from a **three-point** set of observed tail sizes. Jumps account for 82% of
the variance and 193% of the mean — the distribution is the tail.

Three disciplines follow:

1. **The Gaussian shortcut is wrong here.** $\mu/\sigma^2$ gives 2.09×; true
   log-maximisation gives 0.92×. The shortcut overstates by 2.3× because it assumes smooth
   losses. For a short-vol book the *shape* of the distribution decides the size, not the
   Sharpe.
2. **f\* is pinned by the worst sampled loss, not discovered.** At the measured λ, f\* equals
   capital divided by the worst simulated year, so the "optimal capital" that falls out
   (₹10.9L) is the wipe-out threshold by construction. It is reported with that warning
   attached every time.
3. **The decision is a judgement about λ, not an argmax.** λ = 0.15 → f\* = 1.34×;
   λ = 0.45 → 0.83×; λ ≥ 0.7 → **zero, do not run**. Since λ is estimated from three events in
   one quarter, the honest output is the sensitivity curve.

The one stable result is the shape of the growth curve, and it is the actual argument for
running a fraction rather than the maximum:

| Fraction of full size | Growth achieved | Worst simulated year (% of book) |
|---|---|---|
| 0.25 | 34% of best | −27% |
| **0.50** | **64% of best** | **−55%** |
| 0.92 (the argmax) | 100% | −100% |

Half size buys two-thirds of the growth for half the worst case. That trade — not the
optimum — is the reason to size down.

### And the distribution fails its own out-of-sample test

Fitted on campaigns before 2025-01-01 (n = 256), the model implies a **negative** expectation
of −₹8,954 per year, because the fitted gap charge exceeds the body edge. Reality then
delivered +₹1.49L in 2025 (94th percentile) and +₹2.25L in 2026 (**above every simulated
year**). Neither year contained a ≥3% gap.

This is reported as a failure of the model, not a success of the strategy. With
`P(no ≥3% gap in two years | λ = 0.445) = 41%`, two clean years are not evidence that the gap
rate is lower than assumed. The data still cannot distinguish "λ is too high" from "we were
lucky" — but the model is conservative in the meantime, and that is the correct direction to
be wrong in when the error is measured in years of edge.

---

## What this stage establishes

Combining books improves the ratio, but the improvement is bounded by the sample: the p5 is
stable, the worst case is not, block length moves the answer by a third, and one of the three
books has never traded through a high-volatility regime. The only defensible sizing statement
is a curve, contingent on a gap rate estimated from three events.

**Sources.** `backtest_live_books.py`, `sim_portfolio_mc.py`, `mc_support.py`,
`distribution_spec.py`, `kelly_regime_honest.py`, `kelly_capital_inverse.py`,
`explain_mc.py`, `explain_kelly.py`, `strategy_correlation.py`, `portfolio_study.py`.
