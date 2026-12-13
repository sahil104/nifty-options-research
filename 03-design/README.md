# Stage 3 — Design: does the P&L come from the rule, or from the assumption?

Stage 2 left a thin prize: roughly 10% of premium, inside a day-to-day dispersion several
times larger. It also left one trade that could plausibly collect it — **sell the at-the-money
straddle and hold it over a fixed window**.

That sentence is not yet a strategy. This stage turns it into a fully specified object, then
asks whether the result depends on the *rule* at all, or only on the *assumptions around* it.
With 400+ expiries and a dozen free choices, the best parameter is always findable; the
useful question is which parameters matter.

---

## 3.0 The strategy under test

Every stage from here to Stage 7 refers to the same object, so it is defined once. The same
vocabulary is collected in [`GLOSSARY.md`](../GLOSSARY.md).

**A leg** is a single short at-the-money straddle: one call and one put at the same strike,
one lot each, opened at one clock, hedged with a long out-of-the-money "wing", and later
closed or stopped. A leg is the atom of P&L.

**A campaign** is everything a book does for one expiry. Rather than taking one large
position at one moment, the position is built in **tranches** — several legs opened at fixed
clocks, across the last sessions before expiry and the expiry session itself. The result is a
ladder:

```mermaid
flowchart LR
    A["DTE 2<br/>tranches through the day"] --> B["DTE 1<br/>more tranches"] --> C["DTE 0<br/>expiry session"] --> D["Exit clock<br/>all open legs closed"]
    E["Each tranche =<br/>short ATM straddle<br/>+ long OTM wing"] -.-> A
    E -.-> B
    E -.-> C
```

**A book** is a named rule-set on one index: which tranches, what stop each carries, when
everything is closed, and how the wing is sized. Five books on NIFTY and SENSEX are quoted in
the results; a **gate** (Stage 5) decides which of them may hold margin at the same time.

### What is fixed, and what is swept

| Fixed across every quoted result | Value |
|---|---|
| Structure | short ATM straddle per leg, with or without one long OTM wing |
| Strike | at the money, taken from the put–call parity forward |
| Size | 1 lot per tranche (NIFTY 65 units, SENSEX 20); P&L is linear in lots and is rescaled by multiplication |
| Exit | all open legs of a campaign close at one clock on the expiry session |
| Costs | gross of brokerage, with the cost line shown separately |

| Swept in this stage | Range |
|---|---|
| Entry day | DTE 0, 1 or 2 |
| Entry clock | 09:30 → 15:00 in fixed steps |
| Exit clock | 09:30 → 15:29 |
| Stop | 1.10× → 2.6× of the premium collected |

The exact clocks and stop multiples deployed on any live book are **not** published here;
the sweep ranges above are what the analysis rests on.

The three sweeps below test these choices, and they disagree about which one matters.

## 3.1 The exit clock is a flat surface

With the object defined above, the first free parameter is the exit time. A sweep needs a
single subject, so the object is pinned to one book here rather than to the family in §3.0.

It was swept over eight clocks (09:30 → 11:30) on 397 expiries, then extended later to see
where the surface breaks. (This sweep uses the full one-minute option store — 397 expiries —
rather than the 152-day pricing sample of Stage 2, because it needs tradable quotes at every
swept clock, not only at the 09:25 anchor.)

**The subject.** One book rather than the whole family: a NIFTY ladder that opens tranches on
DTE 2, DTE 1 and DTE 0, buys a long wing against every short leg, carries a fixed stop rule,
and closes everything at one clock. That clock is the only thing that changes across the
eight runs.

The narrowness bounds the claim, and the bound is the useful part. The result says the exit
clock does not matter **for this book**. It says nothing about a book with a different stop
rule, a different DTE profile, or no hedge at all — the surface could be steep for those, and
this test would not have found it.

| Exit clock | P&L vs a 12:00 exit | Max drawdown | Sharpe |
|---|---|---|---|
| 10:00 | −7.1% | −13.5% | within 1.61–1.68 |
| 10:30 | −3.8% | −20.0% | within 1.61–1.68 |
| 09:30 → 11:30 (8 clocks) | falls smoothly with an earlier exit | falls with it | **1.61 – 1.68** |
| 12:00 (reference) | — | — | 1.63 |
| 13:00 | higher | higher | 1.45 |
| 15:00 | higher | −₹76,700 | 1.39 |

**Max |t| anywhere in the sweep: 1.04.** Nothing is significant. The mechanism is that
return and drawdown move together: exiting earlier removes theta (less profit) and removes
the afternoon's exposure (less drawdown), so the ratio barely moves. Pushing later is
genuinely worse, and that is the only directional finding — but it is a finding about
holding overnight risk into the close, not about an optimal clock.

**Why the surface is flat, mechanically.** Of this book's 1,288 legs, only 128 are actually
decided on the expiry day: 43% of legs are already stopped out on their entry day. An earlier
exit can therefore remove at most about fifty stops. The parameter that looks most important
turns out to govern a small minority of outcomes.

The correct conclusion is not "10:00 is best". It is **"for a ladder of this shape, the
choice between 09:30 and 11:30 does not matter, so pick on operational grounds"** — and that
is what the deployed configuration does.

## 3.2 The stop, and what a stop rate tells you

Stops are set as a multiple of the entry premium, widening across the day
(1.10× → 2.6× depending on the book). The measured stop rates are informative:

| NIFTY book family | Legs stopped | Interpretation |
|---|---|---|
| DTE-2 → DTE-0 tranche ladder (the book swept in §3.1) | 78.7% | Matches an independent estimate of 79%. High, and it means the stop is the design, not a safety net. |
| DTE-0 intraday ladder | 25–27% | The one acceptance check that **did not** match the live expectation of 40–45%. Flagged, not adjusted. |

A stop that fires on four of five legs is not risk control; it is how the position is
managed. Reporting a "stop" as if it were insurance would misdescribe the strategy. The
mismatch on the DTE-0 rate is recorded rather than tuned away, because the honest use of a
backtest is to contradict its own expectations.

## 3.3 The day-kill never fires

A per-lot intraday loss limit of ₹25,000 is configured on the NIFTY DTE-0 ladder. Over its 360
measured campaigns the worst mark-to-market at a tranche clock was **−₹22,516**. The limit
never triggered by construction.
It is retained as a genuine tail guard, but it is not part of the P&L and no result in this
repository depends on it. Presenting it as a feature would overstate the risk controls.

## 3.4 The execution assumptions dominate everything

This is the most important table in the design stage. It is measured on the **full five-book
stack** — the same gated series used in Stage 5 — over 2020-01-02 → 2026-12-08, because a
fill convention applies to every leg of every book and cannot be tested on one of them.

| Assumption | Eight-year total | Change |
|---|---|---|
| Stops filled at the **trigger price** | ₹41.5L | +73.5% |
| Stops filled at the **next bar's open** (used) | ₹23.9L | baseline |
| Entry one bar later | ₹24.0L | +0.6% |

Two more sensitivities, both load-bearing:

- **Latency.** Modelling 0 ms instead of 300 ms understated the result by about 5%.
- **Fill rule.** Dropping the "stop is evaluated on the bar close" rule understated the
  eight-year total by **23%**.

The pattern is unambiguous: the result is far more sensitive to *how a stop fills* than to
*which stop you choose*. A backtest that reports a stop-filled-at-trigger number is not a
slightly optimistic backtest; it is a different strategy. Everything here is therefore
reported at **next-bar-open**, and the trigger-price figure is quoted alongside it as the
upper bound.

## 3.5 The parameter that means something else

Two unit bugs were caught, both of which would have silently changed an answer rather than
raising an error:

- A stop expressed as a **fraction** in one script (`0.10` → buy back at 1.10×) and as a
  **multiple** in another (`1.10` → 1.10×). Same intent, different number, plausible output
  either way.
- Per-unit and per-rupee columns in the same analysis. Leg P&L was per unit of the
  underlying; hedge-wing P&L was already in rupees. Adding them "raw" produces a wrong
  number that still looks like a P&L.

Both are now written down next to the code. A backtest that cannot say what units its own
columns are in is not reproducible, however well it is documented elsewhere.

---

## What this stage establishes

The window matters much less than the fill convention. That reframes the whole programme:
effort went into *measuring execution* — quote validity, latency, next-bar fills, cost per
order — rather than into further grid searches over clocks. It also sets a reporting rule
used everywhere in this repository: every headline number is quoted at the conservative
fill, with the optimistic one named as a bound.

**Sources.** `backtest_tranche_straddle.py`, `hedge_pnl.py`, `audit_dte1_sweeps.py`,
`backtest_entry_methods.py`, `entry_deltas.py`, `trap5_quantity_aware_fills.md`.
