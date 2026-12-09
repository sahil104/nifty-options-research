# VALIDATION PROTOCOL — how to stop overfitting ourselves

*Written 2026-09-26, after a session in which well over **40** distinct tests were run on
**138 campaigns** — offset sweeps, entry/exit grids, four Monte Carlo variants, eleven
move-distribution scenarios, three regime monitors, and each of those alone and in
combination. At that rate something will look good by chance, and this file exists so that the
difference can be told.*

*Reproduced here as the working document it is, including the rules that were written after a
bug had already been found.*

---

## R0. The standing problem

The sample is small: one market, one regime.

* **138 campaigns**, 2024-01-04 → 2026-09-15 (2.7 years)
* **one market** (NIFTY), one expiry regime (Thursday then Tuesday)
* the options store starts 2024-01-04 and there is no way to extend it backwards

Every threshold, offset, entry time, exit time, session filter and monitor was chosen
*having looked at some part of these 138 observations*. The default assumption must be that a
promising result is fitting noise, and the burden of proof is on the result.

## R1. Label every number EXPLORATORY or CONFIRMATORY

* **EXPLORATORY** — chosen or discovered by looking at the data. It may be reported and
  reasoned with, but **not** used to size a position.
* **CONFIRMATORY** — produced by a procedure frozen before the data it is applied to was
  seen. This is the only kind that may influence capital.

Every table that does not say CONFIRMATORY is exploratory.

## R2. Split the sample BEFORE looking

Fix the split in writing first. The natural arrangement for this project:

| Role | Window | Why |
|---|---|---|
| **development** | 2019-02-01 → 2023-12-31 (weekly-era **spot only**) | options data does not exist, so it can only be used to develop rules about the *move* |
| **confirmation** | 2024-01-04 → 2026-09-15 (options, 138 campaigns) | the only place P&L exists |

A rule developed on 2019–2023 and still working on 2024–2026 is genuinely out-of-sample,
**because no rupee of 2024–2026 P&L was seen while choosing it.** That is the test in
`oos_monitor_validation.py`.

Do not develop and confirm on the same window. Do not "peek and top up".

## R3. Pre-register the threshold, then freeze it

Write down, before running the confirmation:

* the exact feature (e.g. `sd of the 29h move over the trailing 12 real-expiry windows`)
* the exact threshold, **as a raw value** (not a percentile)
* the exact decision rule
* the direction of the expected effect

Changing the threshold after seeing confirmation results converts them to exploratory. There
is no exception for "it was obviously a bit tight".

## R4. Cap the fire rate

A monitor that fires 70% of the time is not a filter, it is a redefinition of the strategy
(this happened: the paired-t monitor fired 80 of 110 weeks). Require the fire rate to sit in a
band — **10% to 40%** — and refuse to use anything outside it. State the fire rate next to
every result, because a filter that removes 5% is a different proposition from one that
removes 40%.

## R5. Run a negative control, every time

Re-run the *same* selection procedure on random or irrelevant features, generate a
distribution of outcomes, and check where the real result sits. If the real result is inside
the noise distribution, it is noise.

`oos_monitor_validation.py` does this with randomly-chosen rolling windows and thresholds on
the same features. **A result that does not beat its own negative control is discarded
regardless of how good it looks.**

## R6. Report the search size

State how many configurations were tried before the headline one. "The best of 15 offsets" is
not the same claim as "this offset". Where a maximum is chosen from a grid, report the whole
grid, and treat an isolated spike as noise unless it sits on a plateau.

## R7. Clear the ECONOMIC bar, not just the statistical one

**A filter is only tradable if the set it excludes is NEGATIVE — not merely below average.**
This is the monitor-3 lesson: `mean|move| > 1.05%` had the *strongest* forward signal of the
three (t −5.13) and was the *only* one that destroyed value, because the weeks it skipped were
still +₹2,257 per campaign.

Check, for every filter:

* mean and total P&L of the **excluded** set
* its win rate
* whether the total with the filter beats the total without it

## R8. Look-ahead protocol (non-negotiable)

No statistic may use a window that had not **closed** before the entry it filters. In this
strategy a window runs `10:00 on D → 15:00 on D+1`, and the *next* entry is `10:00 on D+1` —
i.e. the previous window closes **five hours after** the next entry. Lag every rolling
statistic by one window and **assert** the gap is positive rather than assuming it.

Two look-ahead bugs have already occurred (a z = −27 feature, and a prior-window feature at
z = −5.5). **Rule of thumb: a |z| or |t| above ~5 in a market-prediction screen is a bug until
proven otherwise.**

## R9. Concentration check

Report the top-1 and top-3 campaign as a share of total P&L. **>25% top-1 means it is one
trade, not a trend.** Several offset rows in the offset study failed this (top-1 share 570% at
offset 9).

## R10. Require sign agreement across halves

Split the confirmation window in half (or use several rolling origins) and require the effect
to have the **same sign** in each. A result that only exists in one half is noise. This is the
test that withdrew the earlier "20DMA > 50DMA is the best regime" claim.

## R11. Write the falsification condition in advance

State what would make the rule be abandoned, and make it observable:

* monitor family: *rolling sd(12w) > 1.25% → half size; two consecutive breaches → flat;
  re-enter after sd(12w) < 1.10% for six weeks*
* abandon the strategy if: *the rolling 26-week net P&L goes below −₹120,000, or the paired t
  of (+2 − −2) falls below 1.2*

A rule with no falsification condition is not a rule.

## R12. Freeze the configuration

From the moment this file is written, the strategy parameters in `STRATEGY_SPEC.md` are
**frozen**. Any change (offset, entry time, DTE, strike choice) requires:

1. a written reason that is not "it backtests better",
2. development on the development window only,
3. a confirmation run reported with the result, pass or fail.

Walk-forward only: no retrospective re-optimisation.

## R13. Prefer the estimator that cannot be talked into a story

When two estimators disagree, prefer the one with fewer free choices. Concretely: the smooth
fitted payoff beat the 1-NN lookup across regimes because the 1-NN re-integrates cell-level
noise; and the full-sample correlation beat the tercile split for the same reason. If a result
only appears in the more flexible estimator, it is the estimator talking.

## R14. Sweep the free parameter — a real effect is BROAD, noise is SPIKY

Almost every candidate in this thread has one arbitrary setting: the lookback in a trailing
statistic, the block length, the bucket cut, the number of neighbours. Never report a single
value of it. Sweep it and look at the **shape**.

From `edge_direction_regime.py`: the trailing-drift feature scored **z +1.13 at a 180-day
lookback and +2.27 at 240, but −0.24 at 90 and −0.55 at 120**, with the permutation p on the
money statistic going 0.114 at 180d and 0.021 at 365d. Adjacent lookbacks of the *same*
underlying quantity disagreeing on sign is the noise signature — two settings of a genuinely
real effect are correlated, so they cannot disagree violently.

Corollary: a horizon sweep is itself a multiple test. The best lookback out of 12 needs
p < 0.05/12 to be believable. And a "sign test" across 12 overlapping lookbacks is not 12
observations — count effective independent settings, not rows.

## R15. Ask whether the TARGET has memory before hunting for a predictor

This one would have saved most of the direction work. Before building any predictor for a state
variable, measure the state's own autocorrelation. Quarterly P(down) in the 29h window has
lag-1 autocorrelation **−0.104**, and P(next quarter > 50% | this quarter > 50%) is **46.4%**
versus **48.5%** for the other half — continuation *below* the base rate. There is no
persistence to forecast, so no predictor could have worked, and every promising-looking filter
was fitting a target with no memory.

A run of favourable years (2023, 2024, 2025, 2026) looks like persistence at n = 16. It is not
evidence. Run length under an iid assumption with 6/16 favourable is 1.6 years; three runs with
a longest of 4 cannot reject anything.
