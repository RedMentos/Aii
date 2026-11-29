"""QA regressions for configured primary-channel selection across M1 metric paths.

The primary endpoint is a named physical channel, not channel position zero and
not an average over channels with different units.
"""
from __future__ import annotations

import unittest
from datetime import datetime, timedelta

import numpy as np

from experiments.m1.array_data import ArrayDataset
from experiments.m1.bootstrap import collect_window_errors, paired_block_bootstrap
from experiments.m1.data import DataConfig, MinuteRow
from experiments.m1.metrics import evaluate_predictor


class ZeroPredictor:
    name = "zero"

    def predict(self, batch):
        return np.zeros_like(batch.target)


class ConstantOnePredictor:
    name = "one"

    def predict(self, batch):
        return np.ones_like(batch.target)


def make_dataset(non_primary_value: float) -> ArrayDataset:
    start = datetime(2020, 1, 1)
    rows = [
        MinuteRow(start + timedelta(minutes=i), (non_primary_value, 220.0))
        for i in range(1200)
    ]
    config = DataConfig(
        input_length=8,
        horizon=4,
        max_candidate_input_length=8,
        seasonal_lags=(4, 8),
        primary_channel="Voltage",  # Deliberately not channel index zero.
        train_fraction=0.70,
        validation_fraction=0.15,
    )
    return ArrayDataset(rows, ("Global_active_power", "Voltage"), config)


class PrimaryChannelEdgeTests(unittest.TestCase):
    def _evaluate(self, dataset: ArrayDataset, predictor):
        return evaluate_predictor(
            predictor,
            dataset,
            "validation",
            seed=17,
            primary_start=2,
            primary_end=4,
            report_horizons=(1, 2, 4),
            batch_size=31,
        )

    def test_nonleading_primary_channel_is_used_by_metrics_and_bootstrap(self):
        dataset = make_dataset(1.0)
        zero_metrics, zero_eval_series = self._evaluate(dataset, ZeroPredictor())
        one_metrics, one_eval_series = self._evaluate(dataset, ConstantOnePredictor())

        self.assertEqual(zero_metrics["primary_channel"], "Voltage")
        self.assertEqual(zero_metrics["mae_at_horizons"], {"1": 220.0, "2": 220.0, "4": 220.0})
        self.assertEqual(zero_metrics["primary_mae"], 220.0)
        self.assertEqual(zero_metrics["per_channel_mae"], [1.0, 220.0])
        self.assertEqual(zero_metrics["all_channel_mae_at_horizons"]["4"], 110.5)
        self.assertEqual(one_metrics["primary_mae"], 219.0)

        zero_collected = collect_window_errors(
            ZeroPredictor(), dataset, "validation", seed=17,
            primary_start=2, primary_end=4, batch_size=31,
        )
        one_collected = collect_window_errors(
            ConstantOnePredictor(), dataset, "validation", seed=17,
            primary_start=2, primary_end=4, batch_size=31,
        )
        np.testing.assert_array_equal(zero_eval_series.origin_minute_ids, zero_collected.origin_minute_ids)
        np.testing.assert_array_equal(zero_eval_series.primary_mae, zero_collected.primary_mae)
        np.testing.assert_array_equal(one_eval_series.primary_mae, one_collected.primary_mae)

        bootstrap = paired_block_bootstrap(
            [zero_collected, one_collected],
            reference_model="zero",
            block_len_minutes=60,
            n_resamples=40,
            seed=9,
        )
        candidate = bootstrap["models"]["one"]
        self.assertEqual(candidate["delta_vs_reference"], -1.0)
        self.assertEqual(candidate["delta_ci"], [-1.0, -1.0])

    def test_nonprimary_channel_scale_does_not_leak_into_primary_endpoint(self):
        ordinary = make_dataset(1.0)
        rescaled = make_dataset(500.0)
        ordinary_metrics, ordinary_series = self._evaluate(ordinary, ZeroPredictor())
        rescaled_metrics, rescaled_series = self._evaluate(rescaled, ZeroPredictor())

        self.assertEqual(ordinary_metrics["primary_channel"], "Voltage")
        self.assertEqual(rescaled_metrics["primary_channel"], "Voltage")
        self.assertEqual(ordinary_metrics["primary_mae"], 220.0)
        self.assertEqual(rescaled_metrics["primary_mae"], 220.0)
        self.assertEqual(ordinary_metrics["mae_at_horizons"], rescaled_metrics["mae_at_horizons"])
        self.assertNotEqual(
            ordinary_metrics["all_channel_mae_at_horizons"],
            rescaled_metrics["all_channel_mae_at_horizons"],
        )
        np.testing.assert_array_equal(ordinary_series.primary_mae, rescaled_series.primary_mae)
        np.testing.assert_array_equal(
            ordinary_series.origin_minute_ids, rescaled_series.origin_minute_ids
        )


if __name__ == "__main__":
    unittest.main()
