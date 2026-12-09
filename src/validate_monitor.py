"""
The validation harness — demonstrated on simulated data with known ground truth.

IMPORTANT: this module makes **no claim about the market**. It runs on simulated
series so that the harness can be tested against a case where the right answer is
already known. The real application of this procedure, and its result, are in
06-proof/ (three regime filters that died out of sample).

Why test the tester
-------------------
A validation harness that rejects everything is as useless as one that accepts
everything. This one is run twice:

  1. **Null world** — the feature has no relationship to the outcome. A correct
     harness must find nothing, and the best-of-grid monitor must sit inside the
     distribution produced by randomly permuted features.
  2. **Signal world** — high feature values genuinely raise the probability of a loss.
     A correct harness must recover it, and must show a positive *economic* bar (the
     set it excludes is negative), not merely a good t-statistic.

The procedure implements rules R2 (pre-fixed split), R3 (frozen raw threshold),
R4 (fire-rate band), R5 (negative control) and R7 (economic bar) of
06-proof/VALIDATION_PROTOCOL.md.

Run
---
    python src/validate_monitor.py
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

N_WINDOWS = 700
N_DEVELOPMENT = 400
FIRE_BAND = (0.10, 0.40)
NEGATIVE_CONTROL_DRAWS = 200


@dataclass(frozen=True)
class Monitor:
    """A frozen threshold and everything needed to judge it."""
    threshold: float
    dev_t: float
    dev_fire: float


def simulate(signal: float, seed: int, n: int = N_WINDOWS) -> pd.DataFrame:
    """A short-premium-like series: +1 on a quiet week, -3 on a down week."""
    rng = np.random.default_rng(seed)
    state = np.zeros(n)
    for i in range(1, n):
        state[i] = 0.9 * state[i - 1] + rng.normal()   # persistent volatility state
    prob_down = 1.0 / (1.0 + np.exp(-signal * 1.5 * state))
    down = rng.random(n) < prob_down
    pnl = np.where(down, -3.0, 1.0) + rng.normal(0.0, 0.5, n)
    return pd.DataFrame({"window": np.arange(n), "feature": state,
                         "down": down, "pnl": pnl})


def welch_t(fired: np.ndarray, not_fired: np.ndarray) -> float:
    """Difference in means, not assuming equal variances."""
    if fired.size < 2 or not_fired.size < 2:
        return 0.0
    se = np.sqrt(fired.var(ddof=1) / fired.size + not_fired.var(ddof=1) / not_fired.size)
    return float((fired.mean() - not_fired.mean()) / se) if se > 0 else 0.0


def fit(dev: pd.DataFrame, band: tuple[float, float] = FIRE_BAND) -> Monitor:
    """Pick the threshold that maximises |t| subject to the fire-rate band."""
    best = Monitor(threshold=np.inf, dev_t=0.0, dev_fire=0.0)
    for threshold in np.unique(np.quantile(dev["feature"], np.linspace(0.02, 0.98, 97))):
        fired = dev["feature"].to_numpy() > threshold
        rate = fired.mean()
        if not band[0] <= rate <= band[1]:
            continue
        t = welch_t(dev.loc[fired, "down"].to_numpy(float),
                    dev.loc[~fired, "down"].to_numpy(float))
        if abs(t) > abs(best.dev_t):
            best = Monitor(float(threshold), t, float(rate))
    return best


def evaluate(monitor: Monitor, data: pd.DataFrame) -> dict[str, float]:
    fired = data["feature"].to_numpy() > monitor.threshold
    kept, skipped = data.loc[~fired], data.loc[fired]
    return {
        "fire_rate": float(fired.mean()),
        "down_rate_fired": float(skipped["down"].mean()) if len(skipped) else float("nan"),
        "down_rate_all": float(data["down"].mean()),
        "t": welch_t(data.loc[fired, "down"].to_numpy(float),
                     data.loc[~fired, "down"].to_numpy(float)),
        "pnl_skipped": float(skipped["pnl"].mean()) if len(skipped) else float("nan"),
        "pnl_total_filtered": float(kept["pnl"].sum()),
        "pnl_total_unfiltered": float(data["pnl"].sum()),
    }


def negative_control(data: pd.DataFrame,
                     draws: int = NEGATIVE_CONTROL_DRAWS) -> np.ndarray:
    """The same procedure on data where the feature is independent of the outcome.

    The feature is permuted across the WHOLE series and the dev/confirm split is
    taken afterwards. Permuting only the development half would leave the real
    relationship intact in the confirmation half, and the "null" would then contain
    the effect it is supposed to exclude.
    """
    rng = np.random.default_rng(7)
    out = np.empty(draws)
    for i in range(draws):
        shuffled = data.copy()
        shuffled["feature"] = rng.permutation(shuffled["feature"].to_numpy())
        monitor = fit(shuffled.iloc[:N_DEVELOPMENT])
        out[i] = evaluate(monitor, shuffled.iloc[N_DEVELOPMENT:])["t"]
    return out


def run_world(label: str, signal: float, seed: int) -> None:
    data = simulate(signal=signal, seed=seed)
    dev, confirm = data.iloc[:N_DEVELOPMENT], data.iloc[N_DEVELOPMENT:]

    monitor = fit(dev)
    result = evaluate(monitor, confirm)
    null = negative_control(data)
    percentile = float((null < result["t"]).mean() * 100)
    inside_noise = 5.0 <= percentile <= 95.0

    print(f"\n{'=' * 72}\n{label}\n{'=' * 72}")
    print(f"  frozen threshold ......... {monitor.threshold:+.3f}")
    print(f"  development |t| .......... {abs(monitor.dev_t):.2f} "
          f"(fire rate {monitor.dev_fire * 100:.0f}%)")
    print(f"  confirmation t ........... {result['t']:+.2f} "
          f"(fire rate {result['fire_rate'] * 100:.0f}%)")
    print(f"  down rate: fired vs all .. {result['down_rate_fired'] * 100:.1f}% vs "
          f"{result['down_rate_all'] * 100:.1f}%")
    print(f"  skipped-set mean P&L ..... {result['pnl_skipped']:+.3f}")
    print(f"  total with / without ..... {result['pnl_total_filtered']:,.0f} / "
          f"{result['pnl_total_unfiltered']:,.0f}")
    print(f"  negative control: 5th pct {np.percentile(null, 5):+.2f}, "
          f"median {np.median(null):+.2f}, 95th {np.percentile(null, 95):+.2f}")
    print(f"  real monitor sits at the . {percentile:.0f}th percentile of the null")
    print(f"  verdict .................. "
          f"{'INSIDE the noise band — discard' if inside_noise else 'outside the noise band'}")


def main() -> None:
    print("SIMULATED DATA — this demonstrates the harness, not a market result.")
    print("The real application is in 06-proof/.")
    run_world("WORLD 1 — NULL: the feature carries no information", signal=0.0, seed=11)
    run_world("WORLD 2 — SIGNAL: high feature values raise the loss probability",
              signal=0.55, seed=12)
    print("\n" + "=" * 72)
    print("Read the two worlds together.")
    print("In the null world the development fit still produces a positive t, and the")
    print("confirmation statistic lands inside the negative-control band. That is what")
    print("fitting noise looks like from the inside — nothing is obviously broken,")
    print("the number is simply not distinguishable from a random monitor.")
    print("In the signal world the confirmation statistic survives, the excluded set is")
    print("negative, and the total improves: that is the economic bar (R7), not just a")
    print("t-statistic. A harness that rejected both worlds would be useless; this one")
    print("separates them.")


if __name__ == "__main__":
    main()
