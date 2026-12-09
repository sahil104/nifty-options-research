"""
Straddle Accuracy Index (SAI) — implied versus realised, NIFTY expiry days.

Recomputes findings #2 and #3 from the repository README:

    mean premium 125.56 pts, mean |move| 113.47 pts, SAI 90.4
    a long straddle held to the close: -1,697 pts, t = -1.37 over 152 expiries

Definition
----------
At 09:25 the ATM straddle costs P (call + put). By the close the index has moved |M|.

    SAI = 100 * mean(|M|) / mean(P)

    100  -> implied and realised agree; a zero-edge long straddle
    <100 -> the premium was rich; implied volatility won
    >100 -> the premium was cheap; realised volatility won

Input
-----
data/straddle_accuracy_nifty.csv, one row per expiry, produced by the project's
straddle_accuracy_index.py. Every row already passed the quote-validity filter:
both legs printed volume within five minutes of the 09:25 anchor.

Run
---
    python src/straddle_accuracy.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

# The figures published in 02-pricing/. Kept here so the module fails loudly if the
# bundled data and the written analysis ever drift apart.
EXPECTED = {
    "n_expiries": 152,
    "mean_premium": 125.56,
    "mean_abs_move": 113.47,
    "sai": 90.4,
    "won_pct": 36.8,
    "long_pnl_pts": -1697.5,
    "long_t": -1.37,
}

TOLERANCE = {"n_expiries": 0, "mean_premium": 0.02, "mean_abs_move": 0.02,
             "sai": 0.1, "won_pct": 0.1, "long_pnl_pts": 0.5, "long_t": 0.02}


def load(path: Path | str | None = None) -> pd.DataFrame:
    """Load the per-expiry dataset and coerce the columns this module relies on."""
    path = Path(path) if path else DATA / "straddle_accuracy_nifty.csv"
    df = pd.read_csv(path, parse_dates=["expiry"])
    for col in ("touch_up", "touch_dn"):
        if df[col].dtype != bool:
            df[col] = df[col].astype(str).str.lower().isin({"true", "1"})
    numeric = ["premium", "abs_move_pts", "settle_pts", "long_pnl_pts"]
    df[numeric] = df[numeric].apply(pd.to_numeric, errors="coerce")
    return df.dropna(subset=numeric).reset_index(drop=True)


def summary(df: pd.DataFrame) -> dict[str, float]:
    """The headline statistics. Each one answers a different question."""
    premium = df["premium"].to_numpy(dtype=float)
    moved = df["abs_move_pts"].to_numpy(dtype=float)
    settled = df["settle_pts"].to_numpy(dtype=float)
    pnl = df["long_pnl_pts"].to_numpy(dtype=float)

    # Slope of settlement on premium. A beta below 1 means the expensive days are
    # the over-priced ones: richness is concentrated where the straddle is costly.
    beta, _ = np.polyfit(premium, settled, 1)
    corr = float(np.corrcoef(premium, settled)[0, 1])

    return {
        "n_expiries": float(len(df)),
        "mean_premium": float(premium.mean()),
        "mean_abs_move": float(moved.mean()),
        "sai": float(100.0 * moved.mean() / premium.mean()),
        "won_pct": float(100.0 * (moved > premium).mean()),
        "touch_pct": float(100.0 * (df["touch_up"] | df["touch_dn"]).mean()),
        "long_pnl_pts": float(pnl.sum()),
        "long_pnl_per_expiry": float(pnl.mean()),
        # t on the per-expiry P&L. n is the number of expiries, not trades.
        "long_t": float(pnl.mean() / (pnl.std(ddof=1) / np.sqrt(pnl.size))),
        "settle_beta": float(beta),
        "settle_corr": corr,
    }


def report(stats: dict[str, float]) -> None:
    n = int(stats["n_expiries"])
    print(f"Straddle Accuracy Index — NIFTY, {n} expiry days\n")
    print(f"  mean premium ............ {stats['mean_premium']:>9.2f} pts")
    print(f"  mean absolute move ...... {stats['mean_abs_move']:>9.2f} pts")
    print(f"  SAI ..................... {stats['sai']:>9.1f}   (100 = fair)")
    print(f"  move exceeded premium ... {stats['won_pct']:>8.1f}% of days")
    print(f"  intraday touch of +/-P .. {stats['touch_pct']:>8.1f}%"
          f"   (fair-value reference 81.7%)")
    print(f"  settlement beta ......... {stats['settle_beta']:>9.2f}"
          f"   (corr {stats['settle_corr']:+.3f})")
    print()
    print("Long ATM straddle, 09:25 to the close")
    print(f"  total ................... {stats['long_pnl_pts']:>9.1f} pts "
          f"= Rs {stats['long_pnl_pts'] * 65:>12,.0f} per lot (65 units)")
    print(f"  per expiry .............. {stats['long_pnl_per_expiry']:>9.2f} pts")
    print(f"  t-statistic ............. {stats['long_t']:>9.2f}"
          f"   (|t| < 2: not distinguishable from zero)")
    print()
    print("Reading: the premium is about 10% rich, but the per-expiry dispersion is")
    print("several times larger than that edge, so %d observations cannot separate" % n)
    print("it from zero. The prize on the SHORT side is roughly 11 points per expiry")
    print("against a day-to-day standard deviation of about 100 points.")


def check(stats: dict[str, float]) -> None:
    """Raise if the bundled data no longer reproduces the published numbers."""
    problems = [
        f"{key}: computed {stats[key]:.3f}, published {value:.3f}"
        for key, value in EXPECTED.items()
        if abs(stats[key] - value) > TOLERANCE[key]
    ]
    if problems:
        raise AssertionError("bundled data no longer matches the text:\n  "
                             + "\n  ".join(problems))


if __name__ == "__main__":
    stats = summary(load())
    report(stats)
    check(stats)
    print("\nAll published figures reproduce within tolerance.")
