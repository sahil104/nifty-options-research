"""
Tests for the bundled examples.

These are not tests of trading logic. They are guards that the numbers printed by
the modules still match the numbers written in the analysis, and that the
validation harness still behaves correctly on data where the answer is known.

    python -m pytest tests -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from block_bootstrap import load as load_weekly, synthetic_years, block_sweep  # noqa: E402
from mirror_decomposition import check as check_mirror  # noqa: E402
from mirror_decomposition import decompose  # noqa: E402
from mirror_decomposition import load as load_offsets  # noqa: E402
from straddle_accuracy import check as check_sai  # noqa: E402
from straddle_accuracy import load as load_sai  # noqa: E402
from straddle_accuracy import summary as sum_sai  # noqa: E402
from validate_monitor import N_DEVELOPMENT, evaluate, fit, negative_control, simulate  # noqa: E402


def test_straddle_accuracy_reproduces_published_figures() -> None:
    stats = sum_sai(load_sai())
    check_sai(stats)  # raises AssertionError with a diff if anything has drifted
    assert stats["sai"] < 100, "the premium should be rich in this sample"


def test_mirror_decomposition_reproduces_published_figures() -> None:
    split = decompose(load_offsets())
    check_mirror(split)
    # the structural component must lose money at every complete pair
    assert (split["structure"] < 0).all()
    # and the directional component must dominate the total
    assert (split["direction"] / split["pnl_at_plus_k"] > 0.5).all()


def test_bootstrap_truncates_to_one_year() -> None:
    weekly = load_weekly()
    years = synthetic_years(np.random.default_rng(0), weekly, block=8, n_years=50)
    assert years.shape == (50,)
    # a block of 8 gives 7 blocks = 56 weeks, of which 52 are used
    assert np.isfinite(years).all()


def test_block_length_moves_the_percentile() -> None:
    sweep = block_sweep(load_weekly(), iterations=400)
    assert list(sweep["block"]) == [1, 2, 4, 8, 13, 26]
    spread = sweep["p5"].max() - sweep["p5"].min()
    assert spread > 0, "p5 should respond to the block length"
    # the mean must be far less sensitive than the 5th percentile
    mean_spread = sweep["mean"].max() - sweep["mean"].min()
    assert mean_spread < spread, "the mean should be more stable than the tail"


def _percentile_of_null(signal: float, seed: int) -> float:
    data = simulate(signal=signal, seed=seed)
    monitor = fit(data.iloc[:N_DEVELOPMENT])
    observed = evaluate(monitor, data.iloc[N_DEVELOPMENT:])["t"]
    null = negative_control(data, draws=120)
    return float((null < observed).mean() * 100)


def test_harness_rejects_a_fake_monitor() -> None:
    # null world: the observed statistic must sit inside the noise band
    assert _percentile_of_null(signal=0.0, seed=11) < 95


def test_harness_recovers_a_real_monitor() -> None:
    # signal world: the observed statistic must beat every random monitor
    assert _percentile_of_null(signal=0.55, seed=12) > 95
