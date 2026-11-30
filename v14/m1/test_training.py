"""Small synthetic tests for the M1 training loops."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import torch

from v14.m1.array_data import ArrayDataset
from v14.m1.base import BaseConfig, DirectMAE, FrozenRepresentationProbe, M1JEPA, VICRegControl
from v14.m1.data import DataConfig, MinuteRow
from v14.m1.training import (
    FitConfig, fit_direct_mae, fit_frozen_probe, fit_jepa, fit_vicreg_control,
    write_fit_manifest,
)


class TrainingLoopTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(3)
        start = datetime(2020, 1, 1)
        rows = []
        for i in range(1000):
            value = float(np.sin(i / 20.0) + 0.2 * np.cos(i / 7.0))
            rows.append(MinuteRow(
                start + timedelta(minutes=i),
                (value, float(value * 0.5 + np.sin(i / 5.0) * 0.1)),
            ))
        cfg = DataConfig(
            input_length=5, horizon=2, max_candidate_input_length=5, primary_channel="a",
            seasonal_lags=(2, 4), train_fraction=0.70, validation_fraction=0.15,
        )
        self.rows = rows
        self.dataset = ArrayDataset(rows, ("a", "b"), cfg)
        self.base_cfg = BaseConfig(channels=2, horizon=2, latent_dim=16, hidden_dim=32)
        self.fit_cfg = FitConfig(
            epochs=2, batch_size=64, learning_rate=1e-3,
            patience=2, collapse_weight=0.01,
        )

    def test_jepa_training_updates_online_and_ema_target(self):
        model = M1JEPA(self.base_cfg)
        before = next(model.target_encoder.parameters()).detach().clone()
        report = fit_jepa(model, self.dataset, self.fit_cfg)
        after = next(model.target_encoder.parameters()).detach()
        self.assertGreater(report.optimizer_steps, 0)
        self.assertGreater(report.best_epoch, 0)
        self.assertFalse(torch.equal(before, after))

    def test_jepa_manifest_counts_actual_batches_windows_and_encoder_calls(self):
        rows = list(self.rows)
        # A long missing interval forces ArrayDataset to skip candidate chunks and
        # yield partial batches; accepted_windows // batch_size is not a valid proxy.
        for index in range(160, 340):
            rows[index] = MinuteRow(rows[index].timestamp, (None, None))
        dataset = ArrayDataset(rows, ("a", "b"), self.dataset.config)
        config = BaseConfig(
            channels=2, horizon=2, latent_dim=16, hidden_dim=32,
            predictor_steps=3, predictor_kind="shared",
        )
        fit_config = FitConfig(
            epochs=2, batch_size=64, learning_rate=1e-3,
            patience=2, collapse_weight=0.01,
        )
        expected_train_sizes = [
            int(batch.target.shape[0])
            for batch in dataset.iter_batches("train", batch_size=fit_config.batch_size)
        ]
        expected_validation_sizes = [
            int(batch.target.shape[0])
            for batch in dataset.iter_batches("validation", batch_size=fit_config.batch_size)
        ]
        self.assertTrue(expected_train_sizes)
        self.assertTrue(expected_validation_sizes)
        self.assertLess(sum(expected_train_sizes), dataset.split_stats("train").candidate_windows)

        model = M1JEPA(config)
        report = fit_jepa(model, dataset, fit_config)
        self.assertEqual(len(report.epoch_telemetry), report.epochs_run)
        for epoch in report.epoch_telemetry:
            self.assertEqual(epoch.training_batches, len(expected_train_sizes))
            self.assertEqual(epoch.training_windows, sum(expected_train_sizes))
            self.assertEqual(epoch.training_min_batch_windows, min(expected_train_sizes))
            self.assertEqual(epoch.training_max_batch_windows, max(expected_train_sizes))
            self.assertEqual(epoch.validation_batches, len(expected_validation_sizes))
            self.assertEqual(epoch.validation_windows, sum(expected_validation_sizes))
            self.assertEqual(epoch.validation_min_batch_windows, min(expected_validation_sizes))
            self.assertEqual(epoch.validation_max_batch_windows, max(expected_validation_sizes))
            self.assertEqual(epoch.optimizer_steps, epoch.training_batches)
            self.assertEqual(epoch.training_calls.context_encoder_calls, epoch.training_batches)
            self.assertEqual(epoch.training_calls.target_encoder_calls, epoch.training_batches)
            self.assertEqual(epoch.training_calls.predictor_f_calls, epoch.training_batches * 3)
            self.assertEqual(epoch.validation_calls.context_encoder_calls, epoch.validation_batches)
            self.assertEqual(epoch.validation_calls.target_encoder_calls, epoch.validation_batches)
            self.assertEqual(epoch.validation_calls.predictor_f_calls, epoch.validation_batches * 3)

        manifest = report.to_manifest()
        self.assertEqual(manifest["schema"], "v14.m1.fit_report.v1")
        self.assertEqual(
            manifest["totals"]["training_windows"],
            sum(expected_train_sizes) * report.epochs_run,
        )
        self.assertEqual(
            manifest["totals"]["training_calls"]["predictor_f_calls"],
            len(expected_train_sizes) * report.epochs_run * 3,
        )
        json.dumps(manifest, sort_keys=True)
        self.assertFalse(any("_encode_context_calls" in key for key in model.state_dict()))

    def test_jepa_fit_manifest_persists_provenance_and_exact_batch_telemetry(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fit.json"
            model = M1JEPA(self.base_cfg)
            report = fit_jepa(model, self.dataset, self.fit_cfg, manifest_path=path)
            raw = path.read_bytes()
            self.assertTrue(raw.endswith(b"\\n"))
            self.assertFalse(raw.endswith(b"\\\\n"))
            manifest = json.loads(raw.decode("utf-8"))

            self.assertEqual(manifest["schema"], "v14.m1.fit_report.v1")
            self.assertEqual(
                manifest["run_context"]["dataset"]["dataset_sha256"],
                self.dataset.dataset_sha256,
            )
            self.assertEqual(
                manifest["run_context"]["dataset"]["config_sha256"],
                self.dataset.config_sha256,
            )
            self.assertEqual(
                manifest["run_context"]["dataset"]["split_sha256"],
                self.dataset.split_sha256,
            )
            self.assertEqual(manifest["run_context"]["model_config"], self.base_cfg.__dict__)
            self.assertEqual(manifest["run_context"]["fit_config"], self.fit_cfg.__dict__)
            self.assertEqual(manifest["totals"]["optimizer_steps"], report.optimizer_steps)
            self.assertEqual(
                manifest["totals"]["training_windows"],
                sum(
                    int(batch.target.shape[0])
                    for batch in self.dataset.iter_batches(
                        "train", batch_size=self.fit_cfg.batch_size
                    )
                ) * report.epochs_run,
            )
            self.assertEqual(
                manifest["run_context"]["artifact_scope"],
                "aggregate_telemetry_and_provenance_only_no_weights_or_raw_windows",
            )
            self.assertNotIn("rows", manifest)
            self.assertNotIn("state_dict", manifest)
            self.assertFalse(list(Path(directory).glob(".*.tmp")))

            copy_path = Path(directory) / "copy.json"
            digest = write_fit_manifest(report, copy_path, metadata=manifest["run_context"])
            self.assertEqual(digest, hashlib.sha256(copy_path.read_bytes()).hexdigest())
            original = copy_path.read_bytes()
            with self.assertRaises(FileExistsError):
                write_fit_manifest(report, copy_path, metadata=manifest["run_context"])
            self.assertEqual(copy_path.read_bytes(), original)
            self.assertFalse(list(Path(directory).glob(".*.tmp")))

    def test_jepa_manifest_existing_path_fails_before_training(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "existing.json"
            path.write_text("preserve-me", encoding="utf-8")
            model = M1JEPA(self.base_cfg)
            before = [parameter.detach().clone() for parameter in model.parameters()]
            with self.assertRaises(FileExistsError):
                fit_jepa(model, self.dataset, self.fit_cfg, manifest_path=path)
            self.assertEqual(path.read_text(encoding="utf-8"), "preserve-me")
            for old, current in zip(before, model.parameters(), strict=True):
                torch.testing.assert_close(old, current)

    def test_vicreg_control_trains_from_two_augmented_views(self):
        model = VICRegControl(self.base_cfg)
        before = next(model.encoder.parameters()).detach().clone()
        report = fit_vicreg_control(
            model, self.dataset, self.fit_cfg, noise_std=0.005,
            channel_drop_probability=0.05, random_seed=11,
        )
        after = next(model.encoder.parameters()).detach()
        self.assertGreater(report.optimizer_steps, 0)
        self.assertEqual(report.validation_metric, "VICReg_objective")
        self.assertTrue(np.isfinite(report.best_validation_score))
        self.assertFalse(torch.equal(before, after))

    def test_unshared_recurrent_jepa_trains_from_scratch(self):
        config = BaseConfig(
            channels=2, horizon=2, latent_dim=16, hidden_dim=32,
            predictor_steps=2, predictor_kind="unshared",
        )
        model = M1JEPA(config)
        report = fit_jepa(model, self.dataset, self.fit_cfg)
        self.assertGreater(report.optimizer_steps, 0)
        self.assertEqual(report.validation_metric, "latent_prediction_L1")
        self.assertEqual(len(model.predictor.blocks), 2)

    def test_direct_mae_training_uses_validation_selection(self):
        model = DirectMAE(self.base_cfg)
        report = fit_direct_mae(model, self.dataset, self.fit_cfg)
        self.assertGreater(report.optimizer_steps, 0)
        self.assertTrue(np.isfinite(report.best_validation_score))

    def test_frozen_probe_does_not_update_encoder(self):
        source = M1JEPA(self.base_cfg)
        model = FrozenRepresentationProbe(source.context_encoder, self.base_cfg)
        before = [p.detach().clone() for p in model.encoder.parameters()]
        report = fit_frozen_probe(model, self.dataset, self.fit_cfg)
        self.assertGreater(report.optimizer_steps, 0)
        for old, current in zip(before, model.encoder.parameters(), strict=True):
            torch.testing.assert_close(old, current)
        self.assertTrue(np.isfinite(report.best_validation_score))


if __name__ == "__main__":
    unittest.main()
