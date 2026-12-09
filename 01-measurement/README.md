# Stage 1 — Measurement: can the price series be trusted?

Before any strategy question there is a data question. Three separate problems in this
project could each have produced a wrong P&L without raising an error: the expiry calendar,
the spot tape, and the option quotes. All three were found by disbelieving a result that
looked too clean.

---

## 1.1 The expiry calendar is not one calendar

Indian index options changed their expiry convention twice inside the sample. The repository
originally recorded only the second change, and a 15-year test was quietly conditioned on a
rule that had not existed for most of it.

| Era | Convention | Period |
|---|---|---|
| Monthly | last Thursday of the month | until Jan 2019 |
| Weekly Thursday | every Thursday | Feb 2019 → Aug 2025 |
| Weekly Tuesday | every Tuesday | Sep 2025 → |

The weekly-options launch date is not recorded anywhere in the original repository, so it
was **swept rather than assumed** — the test was re-run under four different assumed launch
dates to see whether the conclusion depended on the guess.

### Sensitivity to the assumed launch

| Assumed launch | Windows | P(expiry day closes down) | z | Mean move (pts) |
|---|---|---|---|---|
| 2008-01-01 | 809 | 51.7% | +0.95 | −3.35 |
| 2015-01-01 | 655 | 51.1% | +0.59 | −4.53 |
| 2019-02-01 | 491 | 51.5% | +0.68 | −5.74 |
| 2021-01-01 | 414 | 52.2% | +0.88 | −4.21 |

The *conclusion* is robust — no assumed launch produces a significant down-tilt. But the
*level* is not: the correctly-defined rate is 51–52%, not the 56.4% first reported from the
options-store subset.

### Drift by era, on real expiry sessions

| Era | n | P(down) | z | Mean | Median | t |
|---|---|---|---|---|---|---|
| Monthly (2011-01 → 2019-01) | 95 | 50.5% | +0.10 | −3.33 | −0.60 | −0.41 |
| **Weekly Thursday (2019-02 → 2025-08)** | **344** | **50.6%** | **+0.22** | −4.55 | −6.97 | −0.42 |
| Weekly Tuesday (2025-09 → 2026-09) | 52 | 59.6% | +1.39 | −17.98 | −53.73 | −0.49 |

The best-powered test of "is there an expiry-day down-tilt" is the Thursday era: 344
sessions at 50.6%, z = +0.22. A coin flip. Only the small Tuesday era — which is also the
in-sample period — shows 59.6%, and at z = +1.39 it is not significant either.

**Lesson recorded from this:** always define the expiry set per era, and never condition a
fifteen-year test on a calendar that only existed for part of it. The earlier 56.4% figure
was an artefact of (a) using only the 2024–2026 options-store subset and (b) applying
"every Thursday" to years that only had a monthly expiry.

---

## 1.2 The spot tape stops ten minutes before the close

From 2026-10-13 the cash spot series ends at roughly 15:28–15:30. On expiry days — when the
last ten minutes are exactly the window that decides the settlement — that truncation
silently removed the most important part of the day. Seven consecutive expiry days were
affected before it was noticed.

The fix is to rebuild the close from **put–call parity** at the last minute in which both
option legs were quoted, rather than trusting the cash print. Validation: on the ten complete
CAS sessions where the cash tape does run to 15:38, parity at 15:38 reproduces the true spot
to **≤ 0.2 points**.

### How bad is the cash print?

On roughly half of expiry days the cash close and the parity-implied close disagree by 15–60
points:

| | NIFTY | SENSEX |
|---|---|---|
| Median disagreement | 15.0 pts | 41.9 pts |
| 90th percentile | 43.8 pts | — |
| Maximum | 119.9 pts | 287.8 pts |

The option chain is internally consistent across 11 strikes on those days, so the cash print
is the noisy observation, not the chain. But the cash tape's high and low are also the source
for intraday touch tests, so both sources are imperfect.

**Why this did not change the headline.** Switching the entire sample to parity closes moves
the Straddle Accuracy Index from 90.4 to 90.5, and the realised-win rate from 36.8% to 35.5%.
The direction and rough size of the result survive a data bug that would have wrecked it at
the close. That is worth stating plainly: a result can be robust to a defect in one field and
still be wrong — the check has to be run, not assumed.

---

## 1.3 Quotes that cannot be traded

Two distinct quote defects appear in the data, and both were found by the numbers looking
impossible rather than by an error being raised.

**Crossed or glitched books.** A first-cut execution-cost calculation said the spread ate
**104% of the gross edge** — a claim that is physically absurd. On inspection, the cost
figure was dominated by rows where the book was crossed or printed a zero ask (one exit
showed a −51.19% spread because the put ask was 0.0). A mid-price is meaningless on such a
book. Excluding them, the same calculation gives **0.034% of notional per round trip**, i.e.
the spread consumed about 19% of the gross edge — which matches an independent earlier
estimate. The lesson is recorded in the code: always sanity-check the spread before believing
a cost number.

**Stale last-traded prices.** In the touch-exit study, 12 of 100 exits were priced below the
option's intrinsic value — impossible for a live quote, and a symptom of using a stale last
trade instead of a two-sided market. Flooring those exits at intrinsic changes the reported
loss from ₹111,366 to ₹59,025 per lot. The *sign* of the loss is robust; the *size* is not.
Any figure from that study is therefore quoted as an upper bound on execution quality.

---

## What this stage establishes

Everything downstream uses series that were checked here first: an expiry calendar that is
defined per era, a close rebuilt from parity where the tape is truncated, and quote validity
filters that exclude rows no trader could have transacted.

**Sources.** `Nifty Backtest/expiry_calendar_eras.py`, `audit_expiry_calendar.py`,
`straddle_accuracy_index.py` (parity reconstruction), `audit_store_coverage.py`,
`go_live_audit.py` (quote-validity checks).
