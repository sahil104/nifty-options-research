"""
Generate every figure in docs/assets/ from the bundled data.

    python src/make_figures.py

Six figures, each carrying one finding:

  1. sai_rolling.png        implied versus realised over time
  2. equity_drawdown.png    the combined stack, cumulatively, with its drawdown
  3. block_length.png       how much the p5 moves when the block length changes
  4. mirror_decomposition.png  the calendar structure versus the directional bet
  5. dev_vs_confirm.png     three monitors that worked in development and not after
  6. outcome_distribution.png  the shape of a short-premium P&L, not its average

Design notes kept deliberately boring: one accent colour per idea, no chartjunk, the
source and sample written on the figure so a screenshot cannot lose its provenance.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from block_bootstrap import block_sweep, load as load_weekly
from mirror_decomposition import decompose, load as load_offsets
from straddle_accuracy import load as load_sai

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "docs" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#1c1c1e"
MUTED = "#6e6e73"
ACCENT = "#0b6e99"
WARN = "#b3491f"
FAINT = "#d8d8dc"

plt.rcParams.update({
    "figure.dpi": 160,
    "savefig.dpi": 160,
    "font.size": 9,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "axes.titlecolor": INK,
    "axes.titlesize": 11,
    "axes.titleweight": "600",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "grid.color": FAINT,
    "grid.linewidth": 0.6,
})


def caption(fig: plt.Figure, text: str) -> None:
    """Source line, wrapped so it never runs off the edge of the image."""
    fig.text(0.012, 0.012, textwrap.fill(text, 122), fontsize=7, color=MUTED,
             ha="left", va="bottom")


def save(fig: plt.Figure, name: str, caption_lines: int = 2) -> None:
    bottom = 0.035 * caption_lines * 1.4
    fig.tight_layout(rect=(0, bottom, 1, 1))
    fig.savefig(OUT / name, facecolor="white")
    plt.close(fig)
    print(f"  wrote docs/assets/{name}")


def lakh(values: np.ndarray) -> np.ndarray:
    return values / 1e5


# ---------------------------------------------------------------- 1. SAI rolling
def fig_sai() -> None:
    df = load_sai().sort_values("expiry")
    ratio = df["abs_move_pts"] / df["premium"]
    rolling = ratio.rolling(12, min_periods=12).mean() * 100
    won = (df["abs_move_pts"] > df["premium"]).rolling(12, min_periods=12).mean() * 100

    fig, ax = plt.subplots(figsize=(7.4, 3.5))
    ax.plot(df["expiry"], rolling, color=ACCENT, lw=1.6, label="Straddle Accuracy Index")
    ax.axhline(100, color=INK, lw=0.9, ls="--")
    ax.fill_between(df["expiry"], 100, rolling, where=rolling < 100,
                    color=ACCENT, alpha=0.10)
    ax.text(df["expiry"].iloc[-1], 101.5, "100 = premium fair", fontsize=7,
            color=MUTED, ha="right")
    ax.set_ylim(min(50, rolling.min() - 8), max(135, rolling.max() + 8))
    ax.set_ylabel("Rolling 12-expiry SAI")
    ax.set_title("Rich on average, and uneven from month to month")
    ax.grid(axis="y")

    ax2 = ax.twinx()
    ax2.plot(df["expiry"], won, color=WARN, lw=1.0, alpha=0.75,
             label="% of days the move beat the premium")
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("Days move > premium (%)", color=WARN)
    ax2.tick_params(axis="y", colors=WARN)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color(WARN)

    handles = [ax.get_lines()[0], ax2.get_lines()[0]]
    ax.legend(handles, [h.get_label() for h in handles], loc="upper left",
              frameon=False, fontsize=8)
    caption(fig, "NIFTY, 152 expiry days, 2024-01-04 to 2026-11-23. Source: "
                 "straddle_accuracy_index.py; derived data in data/.")
    save(fig, "sai_rolling.png")


# ------------------------------------------------------- 2. equity and drawdown
def fig_equity() -> None:
    df = pd.read_csv(DATA / "campaign_pnl.csv", parse_dates=["expiry"])
    daily = df.groupby("expiry")["pnl_gated"].sum().sort_index()
    cumulative = daily.cumsum()
    drawdown = cumulative - cumulative.cummax()

    fig, (ax, axd) = plt.subplots(2, 1, figsize=(7.4, 4.6), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 1.2]})
    ax.plot(cumulative.index, lakh(cumulative.to_numpy()), color=ACCENT, lw=1.6)
    final = cumulative.iloc[-1] / 1e5
    ax.text(0.02, 0.93, f"Rs {final:,.1f} lakh over {len(daily)} expiries",
            transform=ax.transAxes, fontsize=8, color=INK, va="top",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=FAINT))
    ax.set_ylabel("Cumulative gross P&L (Rs lakh)")
    ax.set_title("Five books with the overlap gate, 1 lot each, gross of brokerage")
    ax.grid(axis="y")

    axd.fill_between(drawdown.index, lakh(drawdown.to_numpy()), 0, color=WARN, alpha=0.35)
    axd.plot(drawdown.index, lakh(drawdown.to_numpy()), color=WARN, lw=1.0)
    axd.axhline(0, color=INK, lw=0.8)
    worst = drawdown.min() / 1e5
    axd.text(0.02, 0.10, f"max drawdown Rs {abs(worst):,.2f} lakh",
             transform=axd.transAxes, fontsize=8, color=WARN, va="bottom")
    axd.set_ylabel("Drawdown")
    axd.grid(axis="y")
    caption(fig, "1,343 book-campaigns, 2020-01-02 to 2026-12-08, ordered by expiry. "
                 "Gate costs 12.1% of gross P&L and cuts the drawdown by 8%. "
                 "Source: backtest_live_books.py.")
    save(fig, "equity_drawdown.png")


# ------------------------------------------------------------ 3. block length
def fig_block_length() -> None:
    sweep = block_sweep(load_weekly(), iterations=2_000)
    fig, ax = plt.subplots(figsize=(7.0, 3.3))
    ax.plot(sweep["block"], lakh(sweep["p5"].to_numpy()), marker="o", color=ACCENT,
            lw=1.8, label="5th-percentile year")
    ax.plot(sweep["block"], lakh(sweep["mean"].to_numpy()), marker="s", color=MUTED,
            lw=1.2, ls="--", label="mean year")
    ax.set_xscale("log", base=2)
    ax.set_xticks(sweep["block"], [str(int(b)) for b in sweep["block"]])
    ax.set_xlabel("Moving-block length (weeks) — an unjustified choice")
    ax.set_ylabel("Rs lakh per synthetic year")
    ax.set_title("Same model, six defensible block lengths, a fifth of the p5 apart")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="center right")
    caption(fig, "2,000 synthetic years per block length, averaged over 8 seeds. "
                 "The seed-to-seed wobble is under Rs 20k; the between-block spread "
                 "is Rs 35k. Source: src/block_bootstrap.py.")
    save(fig, "block_length.png")


# ---------------------------------------------------- 4. mirror decomposition
def fig_mirror() -> None:
    sweep = load_offsets()
    split = decompose(sweep)
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    x = np.arange(len(split))
    width = 0.36
    ax.bar(x - width / 2, lakh(split["structure"].to_numpy()), width, color=WARN,
           label="symmetric — the calendar structure")
    ax.bar(x + width / 2, lakh(split["direction"].to_numpy()), width, color=ACCENT,
           label="antisymmetric — the directional bet")
    ax.axhline(0, color=INK, lw=0.9)
    ax.set_xticks(x, [f"offset ±{int(k)}" for k in split.index])
    ax.set_ylabel("Rs lakh over the sample")
    ax.set_title("The calendar loses money; the direction supplies all of the profit")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    for i, (s, d) in enumerate(zip(split["structure"], split["direction"])):
        ax.annotate(f"{d / 1e5:+.1f}", (i + width / 2, d / 1e5), ha="center",
                    va="bottom", fontsize=8, color=ACCENT)
        ax.annotate(f"{s / 1e5:+.1f}", (i - width / 2, s / 1e5), ha="center",
                    va="top", fontsize=8, color=WARN)
    ax.set_ylim(-2.2, 13.8)
    caption(fig, "Symmetric = [P(+k) + P(-k)]/2, antisymmetric = [P(+k) - P(-k)]/2. "
                 "At offset 0, delta-neutral, net P&L is Rs -1.27 lakh — the "
                 "structural part on its own. Source: offset_sign_stability.py.")
    save(fig, "mirror_decomposition.png")


# --------------------------------------------------------- 5. dev vs confirm
def fig_dev_confirm() -> None:
    df = pd.read_csv(DATA / "regime_monitor_results.csv")
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    y = np.arange(len(df))[::-1]

    ax.axvspan(-3.86, 2.50, color=FAINT, alpha=0.55, zorder=0)
    ax.text((-3.86 + 2.50) / 2, len(df) - 0.12,
            "random monitors, 5th-95th percentile", fontsize=7, color=MUTED,
            ha="center", va="top")

    for yi, (_, row) in zip(y, df.iterrows()):
        ax.plot([row["dev_t"], row["confirm_t"]], [yi, yi], color=MUTED, lw=1.4,
                zorder=2)
        ax.scatter(row["dev_t"], yi, s=46, color=ACCENT, zorder=3)
        ax.scatter(row["confirm_t"], yi, s=46, color=WARN, zorder=3)
        ax.annotate(f"{row['dev_t']:+.2f} to {row['confirm_t']:+.2f}",
                    (max(row["dev_t"], row["confirm_t"]) + 0.25, yi),
                    va="center", fontsize=7.5, color=INK)

    top = y[0]
    ax.annotate("development", (df["dev_t"].iloc[0], top - 0.30), ha="center",
                va="top", fontsize=7.5, color=ACCENT)
    ax.annotate("confirmation", (df["confirm_t"].iloc[0], top - 0.30), ha="center",
                va="top", fontsize=7.5, color=WARN)

    ax.axvline(0, color=INK, lw=0.9)
    ax.set_yticks(y, df["monitor"])
    ax.set_ylim(-0.55, len(df) - 0.02)
    ax.set_xlim(-5.9, 3.9)
    ax.set_xlabel("t-statistic on the forward down-rate")
    ax.set_title("Three filters that survived development and died after")
    ax.grid(axis="x")
    caption(fig, "Development 2019-02 to 2023-12 (256 windows, spot only); confirmation "
                 "2024-01 to 2026-09 (139 windows). All three also lowered total P&L. "
                 "Source: oos_monitor_validation.py.")
    save(fig, "dev_vs_confirm.png")


# --------------------------------------------------- 6. outcome distribution
def fig_distribution() -> None:
    df = pd.read_csv(DATA / "campaign_pnl.csv")
    per_expiry = df.groupby("expiry")["pnl_gated"].sum().to_numpy() / 1e3
    p5, p95 = np.percentile(per_expiry, [5, 95])

    fig, ax = plt.subplots(figsize=(7.0, 3.5))
    ax.hist(per_expiry, bins=60, color=ACCENT, alpha=0.75, edgecolor="white", lw=0.4)
    for value, label in ((p5, "5th pct"), (p95, "95th pct")):
        ax.axvline(value, color=WARN, lw=1.1, ls="--")
        ax.annotate(f"{label} {value:,.1f}k", (value, ax.get_ylim()[1] * 0.97),
                    fontsize=7, color=WARN, ha="center", va="top",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="white",
                              edgecolor="none", alpha=0.85))

    stats = (f"mean      {per_expiry.mean():>7,.1f}k\n"
             f"median    {np.median(per_expiry):>7,.1f}k\n"
             f"worst     {per_expiry.min():>7,.1f}k\n"
             f"best      {per_expiry.max():>7,.1f}k\n"
             f"losses    {(per_expiry < 0).mean() * 100:>6.1f}%")
    ax.text(0.985, 0.96, stats, transform=ax.transAxes, ha="right", va="top",
            fontsize=7.5, family="monospace", color=INK,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor=FAINT))

    ax.set_xlabel("P&L per expiry (Rs thousand, 1 lot per book)")
    ax.set_ylabel("Expiries")
    ax.set_title("Fat tails both ways: one expiry is not the average")
    ax.grid(axis="y")
    caption(fig, f"{len(per_expiry)} expiries, 2020-01-02 to 2026-12-08. Excess "
                 "kurtosis 1.9, so both tails are heavier than a normal distribution. "
                 "This is why size is set from the shape and not from the Sharpe.")
    save(fig, "outcome_distribution.png")


if __name__ == "__main__":
    print("Generating figures")
    fig_sai()
    fig_equity()
    fig_block_length()
    fig_mirror()
    fig_dev_confirm()
    fig_distribution()
    print("done")
