# Stage 2 — Pricing: is the premium actually rich, and by how much?

Selling a straddle only pays if the premium exceeds the move that follows. That comparison
needs a single, defensible number. This stage builds one — the **Straddle Accuracy Index** —
and then tests the obvious trade implied by it.

The point of a single index is that it can be wrong in public. A dashboard of twenty
volatility statistics cannot be falsified; one number can.

---

## 2.1 The index

At 09:25 the at-the-money straddle costs $P$ (call + put). By the close the index has moved
$|M|$. Define

$$
\text{SAI} = 100 \times \frac{\mathbb{E}[|M|]}{\mathbb{E}[P]}
$$

- **SAI = 100** — implied and realised agree on average; a zero-edge long straddle.
- **SAI < 100** — the premium is rich; implied volatility won.
- **SAI > 100** — the premium is cheap; realised volatility won.

Conventions, each of which matters more than it looks:

| Choice | Rule | Why |
|---|---|---|
| Anchor | 09:25 close | The last unambiguous pre-entry minute; the 09:15 open is noisy. |
| Strike | Round the **put–call parity forward** to the grid | On 152 of 152 NIFTY days the parity strike was available. Using spot instead misplaces the strike by the cost of carry. |
| Premium | Ce + Pe at that strike | |
| Validity | Both legs must have printed volume within 5 minutes | Otherwise the row is excluded as `stale_quote`, not silently included. |
| Move | Close − spot at 09:25 | Plain, not log. |

## 2.2 Results

**NIFTY, 152 expiry days, 2024-01-04 → 2026-11-23**

| Measure | Value |
|---|---|
| Mean premium | 125.56 pts (0.52% of spot) |
| Mean absolute move | 113.47 pts (0.47%) |
| **SAI** | **90.4** (settlement basis: 91.1) |
| Days the move exceeded the premium | 36.8% |
| Per-day ratio: mean / median | 0.96 / 0.76 |
| Beta of settlement on premium | 0.483 (corr 0.203) |

**SENSEX, 130 expiry days:** SAI 93.2, move exceeded premium 39.1%.

Two things follow. First, the premium is rich by roughly **10%**, not by 50%. Second, the
beta of 0.48 says the richness is concentrated in the expensive days: when the straddle is
costly it tends to be more over-priced, which is why the mean ratio (0.96) sits so far above
the median (0.76).

## 2.3 The path, not just the close

A straddle can be profitable to hold and still be closed early, so the intraday path matters.
The natural reference is the probability that the index touches the band $\pm P$ at some
point:

$$
P\!\left(\max_t |B_t| > 0.7979\,\sigma\sqrt{T}\right) = 81.7\%
$$

because the expected maximum of a Brownian motion is $0.7979\,\sigma\sqrt{T}$. Observed:

| Measure | Observed | Fair value | Reading |
|---|---|---|---|
| Touch rate (any 100 of 152 days) | 65.8% | 81.7% | The band is *wider* than fair — consistent with a rich premium, not underpriced path risk. |
| Median day range ÷ premium | 1.60× | 2.00× | Same fact, expressed differently. |

This inversion is worth stating because the intuitive reading is the wrong one: a low touch
rate looks like "the market is quiet", and it is actually "the option was expensive".

## 2.4 The trade the index implies — and why it does not work

If the premium is 10% rich, buying the straddle should lose about 10% of premium per expiry.
It does:

| Trade | Result per 1 lot | Per expiry | t |
|---|---|---|---|
| Long ATM straddle, 09:25 → close | **−₹110,341** | −11.17 pts | **−1.37** |
| Long ATM straddle, first touch of ±P, else hold | −₹111,366 | −11.27 pts | −2.24 |
| Sweep of the touch multiple (0.75× → 1.50×) | −₹119,098 → −₹107,983 | — | all negative |

The touchdown rule was tested properly — the exit is priced from the one-minute option quotes
at the trigger bar, not assumed to be exactly $P$ — and it recovers about 0.6 points per
expiry. That is noise. A rule that sounds like "take profits at the band" is worth nothing.

**The honest reading of the t-statistic.** −1.37 on 152 observations means the data cannot
distinguish this loss from zero. Per expiry the gross edge available to a *seller* is about
**11 points on a 125-point premium — under 9% of premium**, with a day-to-day standard
deviation several times larger. That is not a comfortable edge; it is a thin one that costs
can erase.

## 2.5 What this stage contributes to the project

It fixes the size of the prize. Everything after this point has to earn its living inside a
~10%-of-premium envelope, which rules out designs that pay meaningful transaction costs,
pay for expensive hedges, or depend on being right about the timing of a move.

**What could be wrong.** 152 observations, one regime, ATM only, one anchor time, one index
family. The index is a measurement of the *average* richness and says nothing about whether
any particular day's premium was right.

**Sources.** `straddle_accuracy_index.py`, `straddle_touch_strategy.py`,
`straddle_accuracy_detail_NIFTY.csv` (bundled in [`data/`](../data/)).

---

## 2.6 What this hands to Stage 3

A rich premium implies exactly one trade: **sell the straddle rather than buy it, and hold it
over a fixed window** so that some of the richness is collected as the window decays. That is
the only structure this stage supports, and it is the object the rest of the repository
studies.

But "sell and hold over a window" is not yet a strategy. Four things have to be decided, and
every one of them is a free choice that the data can be made to endorse after the fact:

| Decision | The range that has to be chosen from |
|---|---|
| When to sell | a clock on the day, and how many days before expiry (DTE) |
| How to build the position | one large entry, or several tranches across the day |
| When to give up | a stop, as a multiple of the premium collected |
| When to close | a clock on the expiry session |

[Stage 3](../03-design/) defines that object precisely, then asks a narrower and more useful
question than "which combination is best": **does the answer move when these choices move, or
is the result determined by the assumptions around them?**
