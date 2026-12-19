---
layout: default
title: Systematic short-premium on NIFTY and SENSEX
---

A research programme into whether a systematic short-volatility program on Indian index
options has an edge that survives honest out-of-sample testing — and what that edge costs in
the tail.

**This is a record of measurement, not a record of returns.** It contains the results that
held, the methods used to check them, and the four candidates that looked convincing and did
not survive.

---

## The question

Index options in India are among the most heavily traded derivative contracts in the world.
The tempting trade is structural: implied volatility usually sits above subsequent realised
volatility, so selling straddles should earn a premium. That argument is old, well known, and
therefore mostly arbitraged.

So the question this project actually asks is narrower:

> Given roughly eight years of one-minute option and spot data, can a short-premium program be
> shown to earn more than its risk — **and can that claim be distinguished from a backtest
> that was tuned until it looked good?**

With 400–500 expiries, one market and one regime, a search over enough parameter grids will
always produce something that looks excellent. Most of the work here is not strategy design.
It is building the apparatus needed to tell the difference.

---

## The order of the work

Each stage exists because the stage before it produced an answer that could not yet be trusted.

| Stage | The question it had to settle |
|---|---|
| **1. Measurement** | Can the price series be trusted? A P&L on a tape that stops ten minutes early is not a P&L. |
| **2. Pricing** | Is the premium rich, and by how much? This sets the size of the prize. |
| **3. Design** | What exactly is the book, and which parameters were swept versus chosen? |
| **4. Protection** | What does the tail cost, in premium and in years of edge? |
| **5. Portfolio** | Does one account earn more than one book — and does the risk add as fast as the return? |
| **6. Proof** | Which of these results survives a pre-registered test? |
| **7. Execution** | How does the system run — and is it the same thing the backtest was measuring? |

---

## Six figures

### The premium is rich on average, and uneven from month to month

![Rolling Straddle Accuracy Index](assets/sai_rolling.png)

The full-sample index is 90.4 over 152 expiries: realised absolute move is 90% of the premium
paid. But the rolling line spends long stretches on both sides of 100, which is why a single
average is a poor description of any given month.

### Five books, one overlap gate

![Cumulative P&L and drawdown](assets/equity_drawdown.png)

₹23.9 lakh gross over 1,343 book-campaigns, maximum drawdown ₹0.90 lakh, 81% of 84 months
positive. The gate gives up 12.1% of gross P&L to reduce the drawdown by 8% — a trade-off,
stated as one.

### Block length is an unjustified choice that moves the 5th percentile

![Block-length sensitivity](assets/block_length.png)

The mean is stable; the tail is not. A 5th percentile quoted without the block length is
over-precision.

### The "calendar edge" is a directional bet

![Mirror decomposition](assets/mirror_decomposition.png)

Splitting each offset pair into a symmetric and an antisymmetric part: the calendar structure
loses ₹1.42 lakh at ±2 strikes, while the directional component contributes +₹11.2 lakh. At
offset zero — delta-neutral — the strategy loses money.

### Three filters that survived development and died after

![Development versus confirmation](assets/dev_vs_confirm.png)

Fitted on 2019–2023 spot data, these monitors produced t-statistics of −4.8, −3.6 and −5.0.
Applied once, blind, to 2024–2026: −0.40, −1.54 and +0.00. All three also *lowered* total P&L.
A randomly generated monitor of the same kind reached −3.86 out of sample.

### One expiry is not the average

![Distribution of expiry P&L](assets/outcome_distribution.png)

Excess kurtosis 1.9. Both tails are heavier than a normal distribution, which is why position
size is set from the shape of the distribution rather than from the Sharpe ratio.

---

## Read more

The full analysis lives in the repository:

- [Stage 1 — Measurement](https://github.com/sahil104/nifty-options-research/blob/main/01-measurement/README.md)
- [Stage 2 — Pricing](https://github.com/sahil104/nifty-options-research/blob/main/02-pricing/README.md)
- [Stage 3 — Design](https://github.com/sahil104/nifty-options-research/blob/main/03-design/README.md)
- [Stage 4 — Protection](https://github.com/sahil104/nifty-options-research/blob/main/04-protection/README.md)
- [Stage 5 — Portfolio](https://github.com/sahil104/nifty-options-research/blob/main/05-portfolio/README.md)
- [Stage 6 — Proof](https://github.com/sahil104/nifty-options-research/blob/main/06-proof/README.md)
- [The validation protocol](https://github.com/sahil104/nifty-options-research/blob/main/06-proof/VALIDATION_PROTOCOL.md)
- [Stage 7 — Execution](https://github.com/sahil104/nifty-options-research/blob/main/07-execution/README.md)

Every figure on this page is generated by `src/make_figures.py` from the derived datasets in
`data/`, so nothing here depends on a private data store to be checked.

---

*Work by [@sahil104](https://github.com/sahil104). Code MIT-licensed; the derived datasets and
written analysis are shared for review and are not investment advice.*
