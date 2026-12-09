# Data — derived aggregates only

Everything in this directory is **derived**, not raw.

| File | Rows | What it is | Built from |
|---|---|---|---|
| `straddle_accuracy_nifty.csv` | 152 | One row per NIFTY expiry: 09:25 ATM straddle premium, absolute move to the close, settlement payoff, touch flags, long-straddle P&L in points | `straddle_accuracy_index.py` |
| `campaign_pnl.csv` | 1,343 | One row per book-campaign: expiry, index, structural book name, gross P&L, gated P&L, legs, stops, hedged legs | `backtest_live_books.py` |
| `weekly_portfolio_pnl.csv` | 361 | The gated five-book P&L summed to Monday-anchored weeks | aggregation of `campaign_pnl.csv` |
| `offset_sweep.csv` | 9 | Calendar-offset sweep: net P&L, mean, win rate, t-statistic per offset in strikes | `offset_sign_stability.py` |
| `regime_monitor_results.csv` | 3 | Development and confirmation t-statistics for the three regime filters, with the P&L change each produced | `oos_monitor_validation.py` |

## What is deliberately excluded

- **Raw exchange data.** One-minute option and spot series are not redistributed here;
  exchange data licensing does not permit it. Only aggregates derived from them are included.
- **Account-level information.** No capital, margin balance, account identifier or order
  identifier appears anywhere in this repository.
- **Live configuration.** Internal book identifiers have been replaced with structural names
  (`positional_2night`, `nifty_dte0_ladder`, `nifty_tranche_dte2`, `sensex_dte0_ladder`,
  `sensex_overnight_dte1`), and the exact deployed entry/exit clock table is not published.

## A note on units

Two unit conventions bit this project and are worth stating:

- `campaign_pnl.csv` is in **rupees**, at 1 lot per book. NIFTY lot = 65 units, SENSEX = 20.
- `straddle_accuracy_nifty.csv` is in **index points**. Multiply by 65 for rupees per NIFTY lot.

A per-unit column and a per-rupee column in the same analysis will produce a wrong number that
still looks like a P&L. Check before adding.
