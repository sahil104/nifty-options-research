# Glossary

The vocabulary is specific to this project and is used from Stage 3 onwards. One reading of
this page is enough to follow every later document.

| Term | Meaning here |
|---|---|
| **Leg** | One short at-the-money straddle: short one call and one put at the same strike, same lot size, opened at one clock. The atom of P&L. Two short options, so a leg's loss is unbounded until it is hedged or closed. |
| **Tranche** | A leg plus the clock it is opened at and the stop it carries. "Three tranches" means three separate legs opened at three fixed times, not one leg sized three times. |
| **Ladder** | The set of tranches that make up one campaign, spread across the day and across the last two or three sessions. The purpose is to average the entry rather than take one view at one moment. |
| **Campaign** | Everything one book does for one expiry: its tranches, its hedging and its exit. A campaign is the natural unit for counting outcomes, because tranches within a campaign share one market move and are not independent. |
| **Book** | A named rule-set applied to one index: which tranches, which stops, when to exit, how to hedge. Five books run against NIFTY and SENSEX in the results quoted here. |
| **DTE** | Days to expiry. **DTE 0** is the expiry session itself. DTE 2 is two sessions before it. Expiry-day mechanics are different enough that DTE 0 is treated as a separate regime throughout. |
| **Wing** | The long out-of-the-money option bought as crash protection against a short leg — "the wing" of the position. Sized as a percentage of spot away from the strike (2% or 4% here), and its cost is a real drag on the result, not a rounding error. |
| **Stop** | A buy-back level for a short leg, expressed as a multiple of the premium collected. A 1.10× stop closes the leg when it costs 10% more than it was sold for. |
| **Gate** | The rule that prevents two books from holding overlapping claims on margin at the same time. A lower-priority book may not take a leg whose holding window overlaps a higher-priority one. |
| **Premium** | What the straddle sells for, in index points. On NIFTY, one point is ₹65 per lot; on SENSEX, ₹20. |
| **Point vs rupee** | Option prices and moves are quoted in **index points**. P&L is quoted in **rupees** after multiplying by the lot size. The two are never mixed in a table; when they are, a silent 65× error is possible. |
| **Exploratory / confirmatory** | A number is exploratory if it was chosen while looking at the data, and confirmatory only if a procedure was frozen before the data it was applied to was seen. Only confirmatory numbers may size a position. See [`06-proof/VALIDATION_PROTOCOL.md`](06-proof/VALIDATION_PROTOCOL.md). |
