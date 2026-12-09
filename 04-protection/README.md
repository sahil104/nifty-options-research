# Stage 4 — Protection: what does the tail actually cost?

A short straddle is short gamma. The premium collected is small and certain; the loss is
large and occasional. Stage 2 sized the first part. This stage prices the second, in three
currencies: premium paid for hedges, margin consumed, and the size of a single-gap event
relative to a year of edge.

The rule applied throughout: **a hedge is a cost, and it has to be justified by what it
saves, not by the fact that it feels responsible.**

---

## 4.1 Hedging: the cost of removing the wing

Wings are bought as a percentage of spot away from the short strike (2%–4%, depending on the
book), and the choice of *when* to buy them turned out to matter more than the width.

| Hedge convention | Effect |
|---|---|
| Wing bought on the **last** overnight session only | Reference (lower cost) |
| Wing bought at 15:15 on **every** session a leg is open | ≈ ₹3.5L more wing premium over 360 campaigns |

The second convention is the defensible one — it is what the deployed rule actually does, so
a backtest that assumes the cheaper one is wrong about the strategy. It is also a clean
example of a systematic bias: an assumption that only hedges the final night understates
cost while looking entirely reasonable in a description.

The wing was also tested for width and shape rather than chosen:

- **Cost curve** (`wing_cost.py`, `wing_cost_skew.py`, `wing_curve.py`) — premium paid as a
  function of distance from the short strike, separately for calls and puts, because the
  skew means the two sides are not symmetric.
- **Truncation** (`hedge_truncation.py`) — what happens when the required strike does not
  exist in the store. It happens on roughly **25% of SENSEX expiries**, where the strike band
  is too narrow for a 2% wing. The nearest strike within two grid steps is substituted, and
  the substitution is **counted** (`n_hedged` vs `n_legs`) rather than hidden. A backtest
  that silently buys the next strike available is buying a different hedge.
- **Anchoring** (`hedge_anchor_spot_vs_strike.py`) — hedging from spot and hedging from the
  short strike give different wings. The choice is stated, not left implicit.

## 4.2 Margin: measured, not proxied

Margin is where a portfolio is most often described in a number that nobody has checked.

| Check | Result |
|---|---|
| Per-book SPAN requirement, summed | equals the whole-book requirement |
| Basket-priced requirement vs broker's blocked figure | **+2.1%** (acceptable agreement) |
| A widely used per-book proxy | **2.8× too high** |
| Utilisation at the time of measurement | **27%** of cash equity |

Two facts matter more than the numbers. First, **there is no netting benefit across books** —
the sum of the parts equals the whole, so a margin plan that assumes offsets between books
is wrong. Second, the proxy that had been used in planning overstated one book by a factor of
2.8 while another book's requirement was omitted entirely. The two errors very nearly
cancelled, which is exactly the failure mode this project keeps finding: two mistakes that
make the answer look right.

Since then, margin is recomputed by hand and compared against the broker's own figure before
any book is added. There is no global margin counter, and paper books consume zero — adding
their hypothetical requirement to the blocked figure is a different kind of wrong.

## 4.3 The tail, in units of a year's work

The useful way to express a gap risk is not rupees, and not a drawdown percentage of a
capital figure. It is **how many years of edge a single event costs.**

| Quantity | Value | Relation |
|---|---|---|
| Base edge, current regime, per year | ≈ ₹1.16L (no-gap case) | 1.0× |
| Same edge with an honest gap charge | ≈ ₹0.39L | 0.34× |
| One 8.7% overnight gap on the two-night book | ≈ ₹3.46L | **≈ 3× the no-gap annual edge** |
| Observed gap frequency | 3 events in 6.7 years, all in Mar–May 2020 | λ ≈ 0.45/yr |

So the position is one good gap away from giving back three years of base edge. That single
sentence is the most important output of this stage, and it is why the sizing work in
[`05-portfolio`](../05-portfolio/) does not use the Sharpe ratio.

**The honest treatment of a three-event tail.** The gap rate is estimated from three
observations that all occurred in one three-month window. `P(no ≥3% gap in two years | λ =
0.445) = 41%`, so two clean years are **not** evidence that the gap rate is low. The data
cannot distinguish "λ is too high" from "we have been lucky". Every downstream sizing figure
therefore reports sensitivity to λ rather than a point estimate.

## 4.4 Why a stop is not protection

For the single-name short book the obvious risk control is a premium stop. It was swept, and
it fails for a structural reason:

| Control | Fires | Effect on worst campaign | Effect on total |
|---|---|---|---|
| Stop at 2× premium | 1 in 3 years | worse | worse |
| Stop at 1.5× premium | 6 of 29 | worse | +₹25k, but no drawdown relief |
| Campaign cap 2% of notional | 3 of 29 | worse | worse |
| Campaign cap 1% of notional | 10 of 29 | −₹18,425 (vs −₹128,756) | −₹156k |

A gap does not cross the trigger; it jumps over it. One name moved from below 2× to 3.6× of
premium between two consecutive 11:15 marks, so no premium stop can be filled at its level.
The only rule that catches the disaster is a small notional cap — and it costs about six
times what it saves by cutting campaigns that would have recovered.

There was also an implementation trap: the first sweep showed a spurious +₹55k because the
engine **re-bought the name it had just stopped**, usually on the same snapshot. A blown-out
name is frequently still the highest-IV name. Any live stop must blacklist the stopped symbol
for the remainder of the campaign.

**Conclusion recorded for this stage:** the control for an overnight gap has to be
*preventive* (position sizing, name filters) rather than *reactive* (a stop that acts the
next morning). That conclusion moves the programme into sizing, which is Stage 5.

---

## What this stage establishes

The hedge and the margin are costs that must be paid to hold the position, and the tail is
large relative to the edge — roughly three years of base profit for a single 8.7% gap. The
remaining question is whether combining weakly correlated books can improve the ratio enough
to matter, and how much of that improvement is an artefact of the resampling method.

**Sources.** `wing_cost.py`, `wing_cost_skew.py`, `wing_curve.py`, `hedge_truncation.py`,
`cheap_wings_only.py`, `margin_structure_test.py`, `analyse_tbs_margin_samples.py`,
`backtest_iv_short_stops.py`, `go_live_audit.py`.
