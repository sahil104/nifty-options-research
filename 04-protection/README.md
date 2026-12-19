# Stage 4 — Protection: what does the tail actually cost?

A short straddle is short gamma. The premium collected is small and certain; the loss is
large and occasional. Stage 2 sized the first part. This stage prices the second, in two
currencies: premium paid for hedges, and the size of a single-gap event relative to a year of
edge.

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

## 4.2 The tail, in units of a year's work

The useful way to express a gap risk is not rupees, and not a drawdown percentage of a
capital figure. It is **how many years of edge a single event costs.**

Book G at 4 lots, 395 clean campaigns, 2019-02-21 → 2026-11-09, net of the wing bill and
charges:

| Quantity | Value | In years of income |
|---|---|---|
| A year's income | ₹4.58 L | 1.0× |
| One reachable gap, every leg winged | 2% of spot × the legs open on the losing side: **₹2.6 L** at the median book (2 legs), ₹5.2 L at the 90th percentile (4 legs), ₹7.8 L at the worst in 402 books (6 legs) | 0.6× / 1.1× / 1.7× |
| Worst single campaign in 7.9 years | −₹73,715 | 0.16× |
| Maximum drawdown | −₹1.84 L | 0.40× |

So one reachable gap costs **about half a year of edge in the typical book, and about one year
at the 90th percentile**. That is what the wing buys: the unhedged two-night book carries a gap
worth roughly three years of its own edge.

**What "reachable" means.** A gap is an overnight move, so it can only arrive at a session
open. Book G holds nothing at the DTE 2 open, and at the DTE 1 and DTE 0 opens its legs are
still covered by the wing bought the previous 15:15 — the wing dies at 09:55, forty minutes
*after* the open. The book is unhedged for hours each day, but those are intraday windows and
no gap can occur in them: a stress test at, say, DTE 1 14:00 prices a shock at a clock where a
gap cannot arrive. "Reachable" means the gap the market can actually deliver.

How much that costs depends on how many legs are alive at the open, which is why the row
above is a distribution and not a number. Across 402 campaigns (the replay file; the income
line is the 395 clean books) the book carried a median of three legs into the expiry open,
two of them on the losing side; the 90th percentile is four on one side, and the worst case
in the sample — 2021-04-29, six puts against one call — is ₹7.8 L. The cap scales with those
legs and nothing else.

The worst campaign on record is the 2026-02-03 overnight gap (+4.9%). One DTE-2 call was
sold at 214.35 and bought back at 456.55 — 2.13× the entry price, because the stop is blind
across a gap — and supplied 86% of the campaign's loss; its wing paid ₹18,070 of it. Eleven
of the twelve legs stopped.

**Why the cap is only as good as the coverage.** Over 383 books, **9 lost more than their own
hedged cap**. The reachable gap is capped; the loss came from the side of the week the wing
does not cover, where the 10% stop is the only protection. A wing that fails to fill puts a
leg back in that position, which is why wing parity is an execution requirement rather than a
detail.

**Gap frequency.** NIFTY gapped more than 3% on 17 of 1,903 sessions in the window — 2.2
times a year — and more than 5% on 5 (0.65 times a year); the largest was −9.1% on
2020-03-23. So this is not a rare-event calculation: the book meets a 3% gap more than twice
a year, and is built to be capped when it does.

## 4.3 Why a stop is not protection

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

The hedge is a cost that must be paid to hold the position, and it does its job: with the 2%
wing on every open leg, a gap costs about one year of edge rather than three. The remaining
question is whether combining weakly correlated books can improve the ratio enough to matter,
and how much of that improvement is an artefact of the resampling method.

**Sources.** `backtest_tranche_straddle.py` (§4.2 Book G returns and blotters), `wing_cost.py`,
`wing_cost_skew.py`, `wing_curve.py`, `hedge_truncation.py`, `cheap_wings_only.py`,
`backtest_iv_short_stops.py` (§4.3), `go_live_audit.py`.
