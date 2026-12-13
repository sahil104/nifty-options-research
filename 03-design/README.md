# Stage 3 — Design: the book, and how each parameter was chosen

Stage 2 left a thin prize — roughly 10% of premium — and one trade that could plausibly
collect it: **sell the at-the-money straddle and hold it over a fixed window**. This section
turns that sentence into a fully specified trading object, **Book G**, and records for every
parameter whether the number came out of a sweep or out of judgement.

That distinction is the point of the section. A sweep is reproducible; a judgement call is
not, so it has to be written down with its reason, or it becomes an unexplained constant that
a later reader cannot evaluate.

---

## 3.0 The book under test

**In one sentence.** Book G sells the at-the-money NIFTY straddle six times per weekly expiry
— three tranches on each of the last two sessions — stops any leg that costs it 10% more than
it sold for, buys a long 2% out-of-the-money wing against every leg still open at 15:15, and
closes everything at 09:55 on the expiry session.

```mermaid
flowchart LR
    A["DTE 2<br/>10:00 · 12:00 · 14:00<br/>three tranches, unhedged"] --> B["DTE 2 15:15<br/>2% wing on every<br/>leg still open"]
    B --> C["DTE 1 09:55<br/>wings expire"]
    C --> D["DTE 1<br/>10:00 · 12:00 · 14:00<br/>three more tranches"]
    D --> E["DTE 1 15:15<br/>2% wing on every<br/>leg still open"]
    E --> F["DTE 0 09:55<br/>everything closed"]
```

The vocabulary — leg, tranche, campaign, wing, DTE — is defined in
[`GLOSSARY.md`](../GLOSSARY.md).

### The parameter register

| Parameter | Value | Chosen by |
|---|---|---|
| Instrument | NIFTY index options, weekly expiry | instrument |
| Structure | one short ATM call and one short ATM put per tranche, same strike | study object |
| Strike | nearest listed strike to the **cash spot** at entry | **sweep** — §3.3 |
| Entry sessions | DTE 2 and DTE 1 | sweep (early, exploratory) — §3.1.2 |
| Tranche clocks | 10:00 / 12:00 / 14:00 on both sessions; six tranches | judgement — still under test, §3.1.4 |
| Lots | 4 per tranche in every headline figure; 1–5 tested and exactly linear | scaling, Stage 5 |
| Stop level | 10% of that leg's own entry premium | **sweep** — §3.4 |
| Stop trigger | the 1-minute close beyond the level, not the tick | **sweep** — §3.6 |
| Stop fill | the next bar's open | convention — §3.6 |
| Wing | long 2% out-of-the-money option, one per open short leg, same right | judgement — §3.1.3 |
| Wing timing | bought 15:15, held one night, expires at the next 09:55 | judgement — §3.1.4 |
| Exit | 09:55 on the expiry session, every open leg at once | **judgement** — §3.1.1 |
| Costs | gross of brokerage, STT and spread; ₹40 per order shown separately | convention |

Two conventions are worth stating because they are easy to violate silently. P&L is quoted
per lot and is exactly linear in lots, so a size change is a multiplication rather than a
re-run. And option prices are in index points while P&L is in rupees — a factor of 65 on
NIFTY — so the two must never be added.

## 3.1 Discretionary parameters

A parameter chosen by judgement is only defensible if two things hold: the data does not
distinguish it from its neighbours, and the reason lies outside the P&L. Where both hold, the
choice is a constraint rather than an optimisation, and it should be labelled as one. Where
they do not, the judgement is an unrecorded optimisation — which is what rule R12 of the
protocol exists to prevent.

### 3.1.1 Exit at 09:55 — the margin handover

**The choice.** Every open leg is closed at 09:55 on the expiry session.

**The reason.** The margin has to be free by 10:00, when the expiry-day book takes its first
tranche. Book G is therefore built to be flat before that session starts, on every expiry,
whether or not the last hour would have paid.

**Why that constraint is affordable.** Because the exit clock on this ladder is a flat surface
(§3.2): eight clocks between 09:30 and 11:30 produced a Sharpe range of 1.61–1.68 with a
maximum |t| of 1.04, so a clock chosen for an operational reason costs nothing measurable.
The decision is not "09:55 is best". It is **"09:55 is free, and it is the one I need"** — and
those are different claims.

The flatness was measured on this ladder at a 4% wing rather than Book G's 2%. A like-for-like
sweep of the exact Book G configuration is outstanding. The mechanism — theta given up against
afternoon exposure avoided, both of which scale with the position rather than with the hedge —
makes a material difference unlikely. Unlikely is not measured.

**What would overturn it.** A clock better than 09:55 by more than two standard errors would
force the margin handover to be priced against that gain instead of assumed free.

### 3.1.2 Entry sessions — an early test

The entry sessions are in the register as a sweep rather than a judgement. They were tested at
the start of the work, before the protocol existed, and the result was that the impact is
largest from **DTE 2 onwards** — which is why the earliest tranche opens two sessions before
expiry rather than one. Because the test predates the pre-registration it is exploratory by
construction, and the register labels it that way rather than promoting it to confirmation.

### 3.1.3 Wing width — a value-at-risk decision

**The choice.** The wing is struck 2% away from the short. Wider wings are cheaper in premium
and worse on everything else.

**The reason.** The width sets the maximum loss per leg, and therefore how many lots a fixed
risk budget can support. A 2% wing caps a leg at 2% of spot; a 5% wing caps it at 5%. At a
fixed structural loss budget the position size scales inversely with the width — so 2%
supports two and a half times the size that 5% does, for the same gap risk. **The wing is
narrow because the book is meant to be large.**

**What it buys, measured.** Two things move in the same direction:

| | 2% wing |
|---|---|
| cap per leg | 2% of spot, fixed at any gap size |
| margin relief | **53%** of the naked requirement at six days to expiry; 43% on the expiry morning |
| wing bill, 4 lots, 7.9 years | −₹13.1 L, about a quarter of gross income |

Wider is worse on both counts: a 5% wing relieves 33% of margin instead of 53%, and caps each
leg at 5% instead of 2%. The relief also **decays into expiry** — 53% at six days, 43% on the
morning that matters — so the wing is least useful as a margin tool exactly when margin is
tightest. That decay is a property of the scan, not of the width.

So the narrow wing caps the gap *and* frees the most margin, which is what a leveraged book
needs. Cap ÷ income stays near 1.0 either way: one bad morning costs about one year's income,
at 2 lots and at 5 alike.

**What it costs.** The wing bill above. Narrower would be worse still: the same 2% wing bought
at entry rather than 15:15 costs ₹21.8 lakh over the same period.

**What would overturn it.** If the extra lots a 2% wing permits do not earn more than the extra
premium it costs, the leverage is not paying for itself. That is a comparison the backtest can
settle, not an opinion.

**One qualifier worth keeping.** The cap is not what binds first. Peak margin — driven by how
many legs are open at once on DTE 2 and DTE 1 — binds well before the structural cap does, and
at DTE 0 the broker charges about three times the payoff-defined risk. The 2% wing helps on
both counts, which is why it survives that objection. But the honest statement is that margin
is what governs the size, and the wing's job is to make the margin relief and the loss cap
move together.

### 3.1.4 Still owed: two parameters

Two parameters remain judgement, and the reason for each is still to be recorded:

| Parameter | Chosen | Status |
|---|---|---|
| Tranche clocks | 10:00 / 12:00 / 14:00 | **Still under test.** A seven-way ladder sweep preferred 10:00 / 11:00 / 12:00 by +22.7% net, in 8 of 8 years — but with a paired t of +1.80 from a best-of-seven search, that winner is not established. The current clocks stay until the test concludes. |
| Wing timing | bought 15:15, one night | At-entry wings are measurably dearer on a one-day option, which is the cost argument. Against it: this leaves DTE 1 intraday unhedged, which is where 60% of campaign peaks fall at 4 lots. What decided 15:15 is not yet written down. |

The clocks row is the honest middle state, and it is worth recording precisely because the
alternative is the common failure: adopting the best result of a seven-way search because it
is the best result. A sweep produced a winner, the winner is not established, and the book
keeps what it has while the test runs.

The three sweeps below are the ones that were run, and they disagree about which parameter
matters.

## 3.2 The exit clock is a flat surface

The exit clock is the one parameter that can be moved without changing anything else: entries,
stops and hedges stay identical, and only the closing minute changes. It was swept over eight
clocks (09:30 → 11:30) on 397 expiries, then extended later to see where the surface breaks.
(This sweep uses the full one-minute option store rather than the 152-day pricing sample of
Stage 2, because it needs tradable quotes at every swept clock, not only at the 09:25 anchor.)

**The subject.** The hedged NIFTY tranche ladder: three tranches a session on DTE 2 and DTE 1,
a long wing against every short leg, a fixed stop rule, and every leg closed at one clock.
That clock is the only thing that changes across the eight runs. Book G is drawn from this
ladder; the sweep ran at a 4% wing rather than Book G's 2%.

The narrowness bounds the claim, and the bound is the useful part. The result says the exit
clock does not matter **for this ladder**. It says nothing about a book with a different stop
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

## 3.3 The strike: the spot, not the parity forward

**The choice.** The short strike is the listed strike nearest to the **cash spot** at the entry
clock. Not the strike nearest to the put–call parity forward, which is the more precise
estimate of where the index actually is.

**Why both were tested.** The parity forward is the better estimate of the level, because it
strips out the basis between the futures and the cash. Stage 2 uses it for exactly that
reason. But it is a *derived* number: it needs two option quotes to be live at the moment of
entry, and it moves when either of them is stale. So the two rules can select strikes a
strike apart — the "one away" case — and the P&L that follows was measured.

**What the comparison found.** The difference is **not significant: t = −1.20**. An earlier
reading of the same comparison claimed an effect of roughly ten standard errors; that was
withdrawn, because the observations were not independent and the pseudo-replication inflated
the statistic. The retraction is part of the record, not a footnote to it.

**Why the spot wins anyway.** Because the decision is not only about P&L — it is about being
able to check the engine. The backtest rounds the spot. If the live engine rounded a parity
forward, every live-versus-backtest difference would be confounded with a strike difference,
and the reconciliation would stop being a test. Rounding the spot makes both run the same
instruction.

**The difference that does matter is *when* the price is read.** The backtest reads the close
of the one-minute bar before the clock; the live engine reads a quote about 1.3 seconds after
it. On NIFTY's 50-point grid that is immaterial. On SENSEX's 100-point grid, two and a half
seconds of drift can cross the 50-point boundary and flip the strike — the likely cause of
four strike-mismatch legs in a paper-versus-backtest comparison on 2026-11-25. The lesson is
that the strike *rule* was never the exposure; the *timing of the read* was.

## 3.4 The stop, and what a stop rate tells you

Stops are set as a multiple of the entry premium, widening across the day
(1.10× → 2.6× depending on the book). The measured stop rates are informative:

| NIFTY book family | Legs stopped | Interpretation |
|---|---|---|
| DTE-2 → DTE-0 tranche ladder (the ladder swept in §3.2) | 78.7% | Matches an independent estimate of 79%. High, and it means the stop is the design, not a safety net. |
| DTE-0 intraday ladder | 25–27% | The one acceptance check that **did not** match the live expectation of 40–45%. Flagged, not adjusted. |

A stop that fires on four of five legs is not risk control; it is how the position is
managed. Reporting a "stop" as if it were insurance would misdescribe the strategy. The
mismatch on the DTE-0 rate is recorded rather than tuned away, because the honest use of a
backtest is to contradict its own expectations.

### Book G: why 10%

Book G carries one flat stop — 10% of each leg's own entry premium — across all six tranches.
That level was swept against 15, 20, 25 and 30% of premium:

| stop | what it does |
|---|---|
| **10%** | chosen: the best risk-adjusted level across every ladder tried |
| 15% / 20% / 25% / 30% | each buys more income and a more than proportional increase in drawdown |

The honest qualifier is that this is a **flat surface, not a peak**. Across the 21 candidate
configurations the chosen cell ranks twelfth on income — ₹1,95,720 a year against a median of
₹2,00,501 — and all 21 were profitable. So 10% is a defensible middle rather than a
discovered optimum. What makes it defensible is the behaviour it produces: 9.4 of every 12
legs stop, the stopped legs lose ₹8.46 lakh a year, and the **2.6 legs that survive earn
₹12.03 lakh**. The whole edge sits on the survivors, which is why a stop that fires on four
legs in five is a design feature and not a defect.

## 3.5 The day-kill never fires

A per-lot intraday loss limit of ₹25,000 is configured on the NIFTY DTE-0 ladder. Over its 360
measured campaigns the worst mark-to-market at a tranche clock was **−₹22,516**. The limit
never triggered by construction.
It is retained as a genuine tail guard, but it is not part of the P&L and no result in this
repository depends on it. Presenting it as a feature would overstate the risk controls.

## 3.6 The execution assumptions dominate everything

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

### The trigger rule: a close, not a tick

Book G evaluates its stop on the 1-minute close, not on the first tick through the level.
That choice was tested rather than assumed, and it very nearly pays for itself:

| Book G, 4 lots, 7.7 years | |
|---|---|
| stops avoided — legs that pierced the level intra-bar but closed back inside | **+₹28.85 L** |
| fills worse than the trigger, on the stops that did fire intraday | **−₹25.74 L** |
| **net value of deciding on a close** | **+₹3.11 L = ₹40,255/yr, about 0.9% of gross** |

163 of 1,026 surviving legs pierced their trigger intra-bar and closed inside it. Those legs
spiked, reverted and decayed to a median of 0.20× the trigger; a tick rule would have turned
them into ordinary 10% losses. The close rule pays for that generosity in worse fills:
median slippage on an intraday stop is +1.9%, the 90th percentile +6.8%, and no fill in 7.7
years went more than 50% past its trigger.

A tick trigger was measured directly and cost **₹57,312 a year at 2 lots, or 29% of income**.
The close requirement is a noise filter, not a delay — which is why it stays. Gap overshoot
is excluded from the debit above, because the first tick after an opening gap is already past
the level and no rule can win that back.

## 3.7 The parameter that means something else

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

And it leaves a written record of which parameters are evidence and which are judgement.
Two of the latter still owe a reason (§3.1.4). That list is the most useful thing this
section produces, because those two numbers are the ones nobody can check.

**Sources.** `backtest_tranche_straddle.py`, `hedge_pnl.py`, `audit_dte1_sweeps.py`,
`backtest_entry_methods.py`, `entry_deltas.py`, `trap5_quantity_aware_fills.md`.
