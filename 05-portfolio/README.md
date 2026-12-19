# Stage 5 — Portfolio: does one account earn more than one book?

Book G is in the market for two nights and a morning. It opens at 10:00 two sessions before
expiry, holds through two overnights, and is flat at 09:55 on expiry morning — 12 h 25 m of
the trading week's 31 h 15 m, about 40% of its hours.

The account also runs other books. They are not described here; call them A–H (nine
series in the data — Book H is carried as its two legs). What matters is that they are
separate books on one capital base, with their own entry and exit clocks.

The question this stage asks is narrow:

> When several books share one account, does the return rise faster than the risk?

Everything below is measured on the 2.4 years in which every book has a backtest —
2024-06-07 → 2026-11-09 — at the sizes the dashboard carries them at: Book G 3 lots, the
two Book H series 2 lots each, the rest 1 lot. Each figure is the engine's own net P&L,
after statutory charges. (Stages 3 and 4 quote Book G at 4 lots over 7.7 years. This
comparison needs the window all the books share, and the SENSEX books begin in mid-2024.)

---

## 5.1 One book's share of the week

| | |
|---|---:|
| First entry | DTE 2 at 10:00 |
| Last exit | DTE 0 at 09:55 — every open leg at once |
| Held | two nights and one morning |
| In the market | 12 h 25 m of 31 h 15 m — **40%** of the week |
| Peak margin, 3 lots | ₹18.0 L |

For the other 60% of the week the account is free, and other books use it. That is the
premise of a portfolio: capital that one book does not need is not dead capital.

The stack's margin makes the same point in another unit. Over the window's 602 sessions the
A–H stack's margin requirement averaged **52%** of its peak (59% at the median), and the
peak — **₹45.3 L** — was reached on **6** sessions. Book G's own ₹18.0 L is 40% of that
peak. The account has to be sized for the worst day; the worst day is 1 in 100.

Two qualifications bound how much the sharing is worth. At the peak the stack needs the
*sum* of the books' single-event requirements — ₹45.3 L — because on those six sessions
their windows do coincide: the margin is time-shared over the week, not reduced at the top.
And the rupee figures come from the margin model — broker-measured where a quote exists,
and a planning figure for Book G, whose ladder has never been priced as a basket — not
from a basket quote.

## 5.2 Only Book G, and all the books

| | Book G alone | Books A–H | Change |
|---|---:|---:|---:|
| Net P&L, 2.4 years | ₹9.0 L | ₹26.0 L | 2.9× |
| Per year | ₹3.7 L | ₹10.8 L | 2.9× |
| Sharpe | 1.50 | 2.12 | +41% |
| P&L volatility, annualised | ₹2.5 L | ₹5.0 L | 2.0× |
| Max drawdown | −₹1.24 L | −₹4.43 L | 3.6× |
| Return ÷ drawdown | 7.24 | 5.88 | −19% |
| Worst day | −₹56,619 | −₹1.52 L | 2.7× |
| Ulcer index | 4.95 | 3.36 | −32% |
| Positive event-days | 54.3% | 57.5% | +3.2 pp |

What the table says:

- **The return adds.** ₹9.0 L → ₹26.0 L, 2.9×, because the other books earn their own
  income on the same account.
- **The volatility adds less.** 2.0× against 2.9×: Sharpe rises from 1.50 to 2.12, and the
  ulcer index — how deep, and for how long, the account sits below its high — falls from
  4.95 to 3.36.
- **The rupee drawdown adds more than the return.** 3.6×, to ₹4.43 L; return ÷ drawdown
  falls from 7.24 to 5.88. That is not a contradiction: this is a larger book. Whether the
  risk added *in proportion* is the comparison with the sum of the parts, below.

Sharpe is on weekly P&L buckets over the full window (zero in a week with no trade), with
no risk-free rate. "Positive event-days" is the share of positive rows: 127 weekly
campaigns for Book G, 252 event-days for the portfolio.

## 5.3 Does the risk add up with the return?

| | Each book alone, summed | One combined path | |
|---|---:|---:|---:|
| Net P&L | ₹26.05 L | ₹26.05 L | 100% |
| Max drawdown | −₹7.64 L | −₹4.43 L | **58%** |
| Return ÷ drawdown | 3.41 | 5.88 | 1.72× |

Each book's own worst drawdown, added together, is ₹7.64 L. Run as one portfolio, the
worst peak-to-trough loss was ₹4.43 L — 58% of that — while the return is 100% of the sum.
That is the whole of the diversification: the return adds, the drawdown does not.

The weekly correlation says it more directly. The eight other series' weekly P&L
correlates with Book G between **−0.19 and +0.47** — the four SENSEX series sit between
−0.19 and +0.04, the four NIFTY series between +0.25 and +0.47. None of them is a copy of
Book G.

**What this does not say.** The common window is 2.4 years of a calm market — annualised
spot volatility 13%, largest daily move 3.8%, no crisis — and contains none of 2020 or
2022. Two of the other series are versions of the same NIFTY structure (they correlate
0.80 with each other), so A–H is fewer independent bets than the count suggests.

---

## What this stage establishes

Book G uses the account's margin for two nights and a morning — 40% of the trading week —
and the other books share the account. Over the common window, run together: return 2.9×,
weekly volatility 2.0×, Sharpe 1.50 → 2.12, and a combined drawdown that is 58% of the sum
of the books' own.

The qualification sits in the same table. The portfolio's rupee drawdown is larger than
Book G's (₹4.43 L against ₹1.24 L) and its return per rupee of drawdown is lower (5.88
against 7.24) — Book G was the most drawdown-efficient book in this window. What improved
is the return per unit of risk; the size of the loss did not.

**Sources.** The backtest dashboard's stored book series (`portfolio_dashboard/series.py`,
`portfolio.py`, `metrics.py`), built by `backtest_tranche_straddle.py` (Books G and H),
`analyze_positional_index.py` (A, D), `backtest_dte1_straddle_repair.py` (B, C),
`hedged_ab.py` (E) and `hedged_ab_fourstep.py` (F).
