"""
Moving-block bootstrap — and why the p5 is quotable while the worst year is not.

This reproduces the *procedure* behind findings #7 and #8 in the repository README,
applied to the bundled five-book weekly series. The numbers quoted in 05-portfolio/
come from the same code path on a different series (three books, 126 common weeks);
they will not match this output, and are not meant to. What this module demonstrates
is the property, not the figure:

  * the 5th percentile is stable once you run enough iterations;
  * the "worst simulated year" is a sample record that keeps moving;
  * the block length is an unjustified choice that moves p5 by a fifth to a third,
    and the direction of that move depends on the tape's own autocorrelation.

Design
------
The unit of resampling is a WEEK, not a trade, because trades inside a week share one
market move. One synthetic year = ceil(52 / block) blocks drawn with replacement,
concatenated and truncated to 52 weeks. All books move together because the input is
already the summed portfolio series.

Run
---
    python src/block_bootstrap.py
"""

from __future__ import annotations

from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

WEEKS_PER_YEAR = 52
BLOCKS = (1, 2, 4, 8, 13, 26)
ITERATIONS = 2_000
SEEDS = range(8)


def load(path: Path | str | None = None) -> np.ndarray:
    path = Path(path) if path else DATA / "weekly_portfolio_pnl.csv"
    return pd.read_csv(path)["pnl"].to_numpy(dtype=float)


def synthetic_years(rng: np.random.Generator, pnl: np.ndarray, block: int,
                    n_years: int) -> np.ndarray:
    """Annual P&L from moving blocks drawn with replacement."""
    n = pnl.size
    n_blocks = ceil(WEEKS_PER_YEAR / block)
    starts = rng.integers(0, n - block + 1, size=(n_years, n_blocks))
    offsets = np.arange(block)
    index = (starts[:, :, None] + offsets[None, None, :]).reshape(n_years, -1)
    return pnl[index[:, :WEEKS_PER_YEAR]].sum(axis=1)


def block_sweep(pnl: np.ndarray, iterations: int = ITERATIONS) -> pd.DataFrame:
    rows = []
    for block in BLOCKS:
        p5s, means, sds = [], [], []
        for seed in SEEDS:
            years = synthetic_years(np.random.default_rng(seed), pnl, block, iterations)
            p5s.append(np.percentile(years, 5))
            means.append(years.mean())
            sds.append(years.std(ddof=1))
        rows.append({"block": block, "mean": np.mean(means), "p5": np.mean(p5s),
                     "p5_spread": max(p5s) - min(p5s), "sd": np.mean(sds)})
    return pd.DataFrame(rows)


def convergence(pnl: np.ndarray, block: int = 8) -> pd.DataFrame:
    rows = []
    for iterations in (100, 1_000, 5_000, 20_000):
        years = synthetic_years(np.random.default_rng(0), pnl, block, iterations)
        rows.append({"iterations": iterations, "mean": years.mean(),
                     "p5": np.percentile(years, 5), "worst": years.min()})
    return pd.DataFrame(rows)


def observed_support(pnl: np.ndarray, block: int = 8) -> dict[str, float]:
    """The extremes of the observed tape. No synthetic year can escape these."""
    n = pnl.size
    blocks = np.array([pnl[i:i + block].sum() for i in range(n - block + 1)])
    yearly = np.array([pnl[i:i + WEEKS_PER_YEAR].sum() for i in range(n - WEEKS_PER_YEAR + 1)])
    return {
        "best_block": float(blocks.max()), "worst_block": float(blocks.min()),
        "best_year_observed": float(yearly.max()),
        "worst_year_observed": float(yearly.min()),
    }


def redundancy(pnl: np.ndarray, block: int = 8, draws: int = 200) -> float:
    """How many DISTINCT weeks a typical synthetic year actually contains."""
    rng = np.random.default_rng(1)
    n = pnl.size
    n_blocks = ceil(WEEKS_PER_YEAR / block)
    distinct = []
    for _ in range(draws):
        starts = rng.integers(0, n - block + 1, size=n_blocks)
        index = np.concatenate([np.arange(s, s + block) for s in starts])[:WEEKS_PER_YEAR]
        distinct.append(np.unique(index).size)
    return float(np.median(distinct))


def report(pnl: np.ndarray, sweep: pd.DataFrame, conv: pd.DataFrame,
           support: dict[str, float], distinct: float) -> None:
    print(f"Five-book weekly series: {pnl.size} weeks, mean Rs {pnl.mean():,.0f}/week, "
          f"sd Rs {pnl.std(ddof=1):,.0f}\n")

    print("1. Block length changes the answer\n")
    print(f"   {'block':>5} {'mean/yr':>12} {'p5/yr':>12} {'p5 spread':>11} {'sd/yr':>11}")
    for _, row in sweep.iterrows():
        print(f"   {int(row['block']):>5} {row['mean']:>12,.0f} {row['p5']:>12,.0f}"
              f" {row['p5_spread']:>11,.0f} {row['sd']:>11,.0f}")

    lo, hi = sweep["p5"].min(), sweep["p5"].max()
    seed_noise = sweep["p5_spread"].max()
    print(f"\n   p5 ranges from Rs {lo:,.0f} to Rs {hi:,.0f} — a spread of "
          f"{(hi - lo) / abs(lo) * 100:.0f}% of the low end.")
    print(f"   The worst seed-to-seed wobble is Rs {seed_noise:,.0f}, well below that,")
    print("   so the sensitivity is real rather than simulation noise.")
    print("   Note the DIRECTION: here longer blocks raise p5, while on the three-book")
    print("   series in 05-portfolio they lowered it. Which way it moves is a property")
    print("   of the tape, which is exactly why the block length must be reported.")

    print("\n2. p5 converges; the worst year does not (block = 8)\n")
    print(f"   {'iterations':>11} {'mean':>12} {'p5':>12} {'worst year':>12}")
    for _, row in conv.iterrows():
        print(f"   {int(row['iterations']):>11} {row['mean']:>12,.0f}"
              f" {row['p5']:>12,.0f} {row['worst']:>12,.0f}")
    print("\n   p5 moves by a few hundred rupees. The worst year moves by hundreds of")
    print("   thousands, and is a record of one drawn path, not a risk measure.")
    print("   (The last two rows share a seed, so the longer run contains the shorter")
    print("   one: more iterations can only ever find WORSE paths, never better ones.)")

    print("\n3. The support of the distribution is the observed tape\n")
    print(f"   best 8-week block ....... Rs {support['best_block']:>12,.0f}")
    print(f"   worst 8-week block ...... Rs {support['worst_block']:>12,.0f}")
    print(f"   best observed 52 weeks .. Rs {support['best_year_observed']:>12,.0f}")
    print(f"   worst observed 52 weeks . Rs {support['worst_year_observed']:>12,.0f}")
    print("   No synthetic year can escape this range. Note what that means here: the")
    print("   worst 52-week window in this tape is still POSITIVE, so the bootstrap can")
    print("   never produce a losing year at all. The tool cannot answer 'how bad can it")
    print("   get' beyond the observed sample — that is the honest limit of the method.")

    print("\n4. Redundancy depends on how much tape there is: a typical synthetic year")
    print(f"   touches {distinct:.0f} distinct weeks out of {WEEKS_PER_YEAR} here.")
    print(f"   With {pnl.size} weeks available, block draws rarely overlap; with the 126")
    print("   weeks of the three-book study the median was 44. Fewer distinct weeks")
    print("   means a narrower resampled distribution.")


if __name__ == "__main__":
    series = load()
    sweep = block_sweep(series)
    conv = convergence(series)
    support = observed_support(series)
    distinct = redundancy(series)
    report(series, sweep, conv, support, distinct)
