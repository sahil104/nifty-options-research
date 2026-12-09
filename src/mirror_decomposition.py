"""
Mirror decomposition — separating a calendar structure from a directional bet.

Recomputes finding #11 from the repository README.

The setup
---------
A calendar spread is sold at an offset k strikes from the money: positive k is out of
the money, negative k into the money. The offset sweep shows every positive offset
profitable and every negative offset losing, in every year of the sample.

That pattern is too clean to be a calendar. The test is symmetry: if the effect were
structural, a position at +k and a position at -k would mirror each other. They do not.
Splitting the pair separates the two components:

    symmetric part  = [P(+k) + P(-k)] / 2   -> the calendar structure
    antisymmetric   = [P(+k) - P(-k)] / 2   -> a directional bet

At k = 2 the calendar itself loses about Rs 1.42 lakh while the directional component
contributes about Rs 11.2 lakh. The "calendar edge" is a delta bet.

Run
---
    python src/mirror_decomposition.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

# Published at k = 2 in 06-proof/.
EXPECTED_STRUCTURE_AT_2 = -142_099.0
EXPECTED_DIRECTION_AT_2 = 1_122_724.0


def load(path: Path | str | None = None) -> pd.DataFrame:
    """Offset sweep: one row per offset, with net P&L over the whole sample."""
    path = Path(path) if path else DATA / "offset_sweep.csv"
    df = pd.read_csv(path)
    df["offset_strikes"] = df["offset_strikes"].astype(int)
    return df.set_index("offset_strikes").sort_index()


def decompose(df: pd.DataFrame) -> pd.DataFrame:
    """Pair each +k with -k and split the pair into symmetric and antisymmetric parts."""
    rows: list[dict[str, float]] = []
    for k in sorted(x for x in df.index if x > 0):
        if -k not in df.index:
            continue  # the bundled sweep is a subset; only complete pairs can be split
        plus = float(df.at[k, "net_pnl"])
        minus = float(df.at[-k, "net_pnl"])
        rows.append({
            "k": k,
            "pnl_at_plus_k": plus,
            "pnl_at_minus_k": minus,
            "mirror_sum": plus + minus,
            "structure": (plus + minus) / 2.0,
            "direction": (plus - minus) / 2.0,
        })
    return pd.DataFrame(rows).set_index("k")


def report(df: pd.DataFrame, split: pd.DataFrame) -> None:
    print("Offset sweep (net P&L over the sample)\n")
    print(f"  {'offset':>6} {'net P&L':>14} {'mean':>10} {'win %':>7} {'t':>6}")
    for idx, row in df.iterrows():
        print(f"  {int(idx):>+6} {row['net_pnl']:>14,.0f} {row['mean_per_campaign']:>10,.0f}"
              f" {row['win_rate_pct']:>7.1f} {row['t_stat']:>6.2f}")

    print("\nMirror decomposition — [P(+k) + P(-k)]/2 and [P(+k) - P(-k)]/2\n")
    print(f"  {'k':>4} {'mirror sum':>14} {'structure':>14} {'direction':>14}"
          f" {'direction share':>16}")
    for k, row in split.iterrows():
        total = row["pnl_at_plus_k"]
        share = row["direction"] / total * 100.0 if total else float("nan")
        print(f"  {int(k):>4} {row['mirror_sum']:>14,.0f} {row['structure']:>14,.0f}"
              f" {row['direction']:>14,.0f} {share:>15.0f}%")

    if 0 in df.index:
        print(f"\n  Cross-check at offset 0 (delta-neutral): net P&L "
              f"{df.at[0, 'net_pnl']:,.0f}")
        print("  That figure is the structural component on its own. Switch off the")
        print("  directional exposure and the edge disappears.")

    at2 = split.loc[2]
    print(f"\n  At k = 2: structure {at2['structure']:,.0f}  |  "
          f"direction {at2['direction']:,.0f}")
    print("  The mirror sum is negative for every k, so +k and -k are not mirrors.")
    print("  The calendar is not the edge. The direction is, and it is unproven.")


def check(split: pd.DataFrame) -> None:
    at2 = split.loc[2]
    for key, expected in (("structure", EXPECTED_STRUCTURE_AT_2),
                          ("direction", EXPECTED_DIRECTION_AT_2)):
        if abs(at2[key] - expected) > 1.0:
            raise AssertionError(f"k=2 {key}: computed {at2[key]:,.0f}, "
                                 f"published {expected:,.0f}")
    if not (split["mirror_sum"] < 0).all():
        raise AssertionError("expected every mirror sum to be negative")


if __name__ == "__main__":
    sweep = load()
    split = decompose(sweep)
    report(sweep, split)
    check(split)
    print("\nPublished decomposition reproduces.")
