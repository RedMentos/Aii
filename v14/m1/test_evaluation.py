"""Tests for forecast metrics and paired temporal-block bootstrap."""
from __future__ import annotations

import unittest
from datetime import datetime, timedelta

import numpy as np
import torch

from v14.m1.array_data import ArrayDataset
from v14.m1.data import DataConfig, MinuteRow
from v14.m1.evaluation import (
    collect_model_errors,
    forecast_metrics,
    paired_block_bootstrap,
    per_window_primary_mae,
)


class ZeroForecast(torch.nn.Module):
    def forward(self, bundle):
        return torch.zeros(
            (bundle.x.shape[0], 60, bundle.x.shape[-1]),
            dtype=bundle.x.dtype,
            device=bundle.x.device,
        )


class EvaluationTests(unittest.TestCase):
    def test_primary_endpoint_uses_selected_channel_and_reports_secondaries(self):
        target = np.zeros((2, 60, 3), dtype=np.float32)
        prediction = np.zeros_like(target)
        prediction[:, 14:60, 0] = 2.0
        prediction[:, 14:60, 1] = 100.0
        prediction[:, 14:60, 2] = 50.0
        prediction[:, 0:14, :] = 1000.0
        report = forecast_metrics(target, prediction, primary_channel_index=0)
        self.assertEqual(report.mae_at_15, 2.0)
        self.assertEqual(report.mae_at_30, 2.0)
        self.assertEqual(report.mae_at_60, 2.0)
        self.assertEqual(report.primary_mae_15_60, 2.0)
        self.assertEqual(report.primary_channel_index, 0)
        np.testing.assert_allclose(report.mae_15_60_by_channel, [2.0, 100.0, 50.0])
        np.testing.assert_allclose(
            per_window_primary_mae(target, prediction, primary_channel_index=0),
            [2.0, 2.0],
        )

    def test_primary_metric_can_select_a_nonzero_channel(self):
        target = np.zeros((1, 60, 2), dtype=np.float32)
        prediction = np.zeros_like(target)
        prediction[:, 14:60, 0] = 2.0
        prediction[:, 14:60, 1] = 10.0
        report = forecast_metrics(target, prediction, primary_channel_index=1)
        self.assertEqual(report.primary_mae_15_60, 10.0)
        np.testing.assert_allclose(
            per_window_primary_mae(target, prediction, primary_channel_index=1),
            [10.0],
        )

    def test_invalid_primary_channel_index_is_rejected(self):
        target = np.zeros((1, 60, 2), dtype=np.float32)
        with self.assertRaises(ValueError):
            forecast_metrics(target, target, primary_channel_index=2)
        with self.assertRaises(ValueError):
            per_window_primary_mae(target, target, primary_channel_index=-1)

    def test_streaming_errors_use_dataset_primary_channel(self):
        start = datetime(2020, 1, 1)
        rows = []
        for i in range(2000):
            a = 1.0 + 0.1 * np.sin(i / 17.0)
            b = 10.0 + 2.0 * np.cos(i / 23.0)
            rows.append(MinuteRow(start + timedelta(minutes=i), (float(a), float(b))))
        config = DataConfig(
            input_length=5,
            horizon=60,
            max_candidate_input_length=5,
            primary_channel="b",
            seasonal_lags=(60, 120),
            train_fraction=0.70,
            validation_fraction=0.15,
        )
        dataset = ArrayDataset(rows, ("a", "b"), config)
        expected_targets = np.concatenate(
            [batch.target for batch in dataset.iter_batches("validation", batch_size=64)],
            axis=0,
        )
        expected_by_channel = np.abs(expected_targets[:, 14:60, :]).mean(axis=(0, 1))
        expected_primary_per_origin = np.abs(expected_targets[:, 14:60, 1]).mean(axis=1)

        result = collect_model_errors(
            ZeroForecast(), dataset, split="validation", batch_size=64,
        )
        self.assertEqual(result.primary_channel_index, 1)
        np.testing.assert_allclose(result.primary_mae, expected_primary_per_origin, rtol=1e-6, atol=3e-6)
        np.testing.assert_allclose(result.mae_15_60_by_channel, expected_by_channel, rtol=1e-6, atol=3e-6)
        self.assertGreater(result.primary_mae.mean(), result.mae_15_60_by_channel[0] * 5.0)

    def test_bootstrap_uses_temporal_blocks_and_averages_seeds(self):
        origins = np.arange(0, 10000, 10, dtype=np.int64)
        base = np.linspace(0.5, 1.5, origins.size)
        a = np.stack((base + 0.1, base + 0.2))
        b = np.stack((base + 0.3, base + 0.5))
        result = paired_block_bootstrap(
            {"JEPA": a, "Persistence": b}, origins, "JEPA", "Persistence",
            block_length=1000, n_bootstrap=200, random_seed=5,
        )
        self.assertEqual(result.block_count, 10)
        self.assertEqual(result.bootstrap_replicates, 200)
        self.assertAlmostEqual(result.point_difference_a_minus_b, -0.25, places=6)
        self.assertEqual(len(result.per_seed_differences), 2)
        self.assertGreater(result.seed_difference_std, 0.0)
        self.assertLess(result.confidence_interval_high, 0.0)

    def test_metric_helpers_reject_empty_window_batches(self):
        empty = np.empty((0, 60, 2), dtype=np.float32)
        with self.assertRaises(ValueError):
            forecast_metrics(empty, empty, primary_channel_index=0)
        with self.assertRaises(ValueError):
            per_window_primary_mae(empty, empty, primary_channel_index=0)

    def test_bootstrap_rejects_empty_seed_axis(self):
        origins = np.arange(5, dtype=np.int64)
        empty = np.empty((0, origins.size), dtype=np.float64)
        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                {"A": empty, "B": empty}, origins, "A", "B", block_length=2,
            )

    def test_bootstrap_rejects_nonvector_noninteger_and_negative_origins(self):
        errors = np.ones((1, 5), dtype=np.float64)
        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                {"A": errors, "B": errors}, np.arange(5).reshape(1, 5),
                "A", "B", block_length=2,
            )
        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                {"A": errors, "B": errors}, np.arange(5, dtype=np.float64),
                "A", "B", block_length=2,
            )
        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                {"A": errors, "B": errors}, np.arange(-1, 4, dtype=np.int64),
                "A", "B", block_length=2,
            )

    def test_bootstrap_rejects_misaligned_seeds_or_origins(self):
        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                {"A": np.zeros((2, 5)), "B": np.zeros((1, 5))},
                np.arange(5), "A", "B", block_length=2,
            )


if __name__ == "__main__":
    unittest.main()
