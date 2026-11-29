"""Tests for paired temporal-block bootstrap semantics."""
from __future__ import annotations

import unittest

import numpy as np

from datetime import datetime, timedelta

from experiments.m1.array_data import ArrayDataset
from experiments.m1.bootstrap import WindowErrorSeries, collect_window_errors, paired_block_bootstrap
from experiments.m1.data import DataConfig, MinuteRow


class ZeroPredictor:
    name = "zero"

    def predict(self, batch):
        return np.zeros_like(batch.target)


class PairedBlockBootstrapTests(unittest.TestCase):
    def _series(self):
        # Four seven-day blocks, two seeds; candidate is exactly 0.5 MAE better.
        origins = np.arange(28 * 24, dtype=np.int64) * 60
        reference = np.repeat(np.array([1.0, 2.0, 3.0, 4.0]), 7 * 24)
        candidate = reference - 0.5
        return [
            WindowErrorSeries("reference", seed, origins.copy(), reference.copy())
            for seed in (11, 22)
        ] + [
            WindowErrorSeries("candidate", seed, origins.copy(), candidate.copy())
            for seed in (11, 22)
        ]

    def test_paired_blocks_produce_expected_delta_and_ci(self):
        result = paired_block_bootstrap(
            self._series(), reference_model="reference",
            block_len_minutes=7 * 1440, n_resamples=300, seed=4,
        )
        candidate = result["models"]["candidate"]
        self.assertAlmostEqual(candidate["delta_vs_reference"], -0.5)
        self.assertAlmostEqual(candidate["delta_ci"][0], -0.5)
        self.assertAlmostEqual(candidate["delta_ci"][1], -0.5)
        self.assertEqual(result["n_blocks"], 4)
        self.assertEqual(candidate["seed_variance"], 0.0)

    def test_same_seed_must_exist_for_each_model(self):
        items = self._series()[:-1]
        with self.assertRaises(ValueError):
            paired_block_bootstrap(items, reference_model="reference", n_resamples=10)

    def test_forecast_origins_must_match_across_models_and_seeds(self):
        items = self._series()
        changed = items[-1]
        items[-1] = WindowErrorSeries(
            changed.model, changed.seed, changed.origin_minute_ids + 1, changed.primary_mae
        )
        with self.assertRaises(ValueError):
            paired_block_bootstrap(items, reference_model="reference", n_resamples=10)

    def test_partial_temporal_blocks_are_weighted_by_window_count(self):
        origins = np.arange(8 * 24, dtype=np.int64) * 60
        errors = np.concatenate((np.ones(7 * 24), np.full(24, 5.0)))
        result = paired_block_bootstrap(
            [WindowErrorSeries("reference", 1, origins, errors)],
            reference_model="reference", block_len_minutes=7 * 1440, n_resamples=200, seed=4,
        )
        self.assertAlmostEqual(result["models"]["reference"]["mae"], 1.5)
        self.assertEqual(result["block_len_minutes"], 7 * 1440)
        self.assertEqual(result["block_anchor_minute_id"], int(origins[0]))
        self.assertEqual(result["n_blocks"], 2)

    def test_collect_window_errors_uses_configured_primary_channel(self):
        start = datetime(2020, 1, 1)
        rows = [
            MinuteRow(start + timedelta(minutes=i), (1.0, 220.0))
            for i in range(1200)
        ]
        config = DataConfig(
            input_length=8, horizon=4, max_candidate_input_length=8,
            seasonal_lags=(4, 8), primary_channel="Global_active_power",
            train_fraction=0.70, validation_fraction=0.15,
        )
        dataset = ArrayDataset(rows, ("Global_active_power", "Voltage"), config)
        series = collect_window_errors(
            ZeroPredictor(), dataset, "validation", seed=17,
            primary_start=2, primary_end=4, batch_size=32,
        )
        self.assertTrue(np.all(series.primary_mae == 1.0))

    def test_results_are_deterministic_for_fixed_seed(self):
        first = paired_block_bootstrap(self._series(), reference_model="reference", n_resamples=50, seed=8)
        second = paired_block_bootstrap(self._series(), reference_model="reference", n_resamples=50, seed=8)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
