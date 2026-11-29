"""M1 forecast metrics and paired temporal-block bootstrap statistics."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np
from .array_data import ArrayDataset, InputBundle


@dataclass(frozen=True)
class MetricReport:
    primary_channel_index: int
    mae_at_15: float
    mae_at_30: float
    mae_at_60: float
    primary_mae_15_60: float
    mae_15_60_by_channel: tuple[float, ...]


@dataclass(frozen=True)
class WindowErrorSet:
    origin_indices: np.ndarray
    primary_mae: np.ndarray
    mae_at_15: np.ndarray
    mae_at_30: np.ndarray
    mae_at_60: np.ndarray
    primary_channel_index: int
    mae_15_60_by_channel: np.ndarray


@dataclass(frozen=True)
class BootstrapReport:
    model_a: str
    model_b: str
    point_difference_a_minus_b: float
    confidence_interval_low: float
    confidence_interval_high: float
    confidence_level: float
    block_length: int
    block_count: int
    bootstrap_replicates: int
    per_seed_differences: tuple[float, ...]
    seed_difference_std: float


def _validate_primary_channel_index(index: int, channel_count: int) -> None:
    if type(index) is not int or not 0 <= index < channel_count:
        raise ValueError("primary_channel_index must identify one channel in the target")


def forecast_metrics(
    target: np.ndarray,
    prediction: np.ndarray,
    *,
    primary_channel_index: int,
) -> MetricReport:
    """Compute the preregistered single-channel primary endpoint and per-channel secondary MAE."""
    y = np.asarray(target, dtype=np.float64)
    p = np.asarray(prediction, dtype=np.float64)
    if y.shape != p.shape or y.ndim != 3 or y.shape[1] < 60:
        raise ValueError("target and prediction must share shape [windows, horizon>=60, channels]")
    if y.shape[0] < 1:
        raise ValueError("metrics require at least one forecast window")
    if not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("metrics require finite target and prediction values")
    _validate_primary_channel_index(primary_channel_index, y.shape[-1])
    absolute = np.abs(y - p)
    by_channel = absolute[:, 14:60, :].mean(axis=(0, 1))
    return MetricReport(
        primary_channel_index=primary_channel_index,
        mae_at_15=float(absolute[:, 14, primary_channel_index].mean()),
        mae_at_30=float(absolute[:, 29, primary_channel_index].mean()),
        mae_at_60=float(absolute[:, 59, primary_channel_index].mean()),
        primary_mae_15_60=float(by_channel[primary_channel_index]),
        mae_15_60_by_channel=tuple(float(value) for value in by_channel),
    )


def per_window_primary_mae(
    target: np.ndarray,
    prediction: np.ndarray,
    *,
    primary_channel_index: int,
) -> np.ndarray:
    """One primary-channel scalar error per origin for paired temporal-block resampling."""
    y = np.asarray(target, dtype=np.float64)
    p = np.asarray(prediction, dtype=np.float64)
    if y.shape != p.shape or y.ndim != 3 or y.shape[1] < 60:
        raise ValueError("target and prediction must share shape [windows, horizon>=60, channels]")
    if y.shape[0] < 1:
        raise ValueError("metrics require at least one forecast window")
    if not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("metrics require finite target and prediction values")
    _validate_primary_channel_index(primary_channel_index, y.shape[-1])
    return np.abs(
        y[:, 14:60, primary_channel_index] - p[:, 14:60, primary_channel_index]
    ).mean(axis=1)


def paired_block_bootstrap(
    errors_by_model: Mapping[str, np.ndarray],
    origin_indices: np.ndarray,
    model_a: str,
    model_b: str,
    *,
    block_length: int,
    n_bootstrap: int = 2000,
    confidence_level: float = 0.95,
    random_seed: int = 20261123,
) -> BootstrapReport:
    """Paired block bootstrap with identical sampled time blocks for all models/seeds.

    Each model array has shape [seeds, windows] and contains per-window primary
    channel MAE. Seeds are averaged inside each replicate; they are never treated
    as independent temporal observations. Per-seed paired effects are reported
    separately from the temporal-block confidence interval.
    """
    if model_a not in errors_by_model or model_b not in errors_by_model:
        raise KeyError("both requested model names must be present")
    raw_origins = np.asarray(origin_indices)
    if raw_origins.ndim != 1 or not np.issubdtype(raw_origins.dtype, np.integer):
        raise ValueError("origin_indices must be a one-dimensional integer array")
    origins = raw_origins.astype(np.int64, copy=False)
    if np.any(origins < 0):
        raise ValueError("origin_indices must be non-negative raw minute indices")
    a = np.asarray(errors_by_model[model_a], dtype=np.float64)
    b = np.asarray(errors_by_model[model_b], dtype=np.float64)
    if a.ndim != 2 or b.shape != a.shape or a.shape[1] != origins.size or a.shape[0] < 1:
        raise ValueError("model errors must share shape [seeds>=1, windows] aligned to origin_indices")
    if origins.size < 1 or type(block_length) is not int or block_length < 1:
        raise ValueError("origins and integer block_length must be positive")
    if type(n_bootstrap) is not int or n_bootstrap < 1:
        raise ValueError("n_bootstrap must be a positive integer")
    if not 0.0 < confidence_level < 1.0:
        raise ValueError("confidence_level must be in (0, 1)")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("bootstrap errors must be finite")
    if len(np.unique(origins)) != origins.size:
        raise ValueError("origin_indices must be unique")
    order = np.argsort(origins)
    origins = origins[order]
    a = a[:, order]
    b = b[:, order]

    block_keys = origins // block_length
    unique_blocks = np.unique(block_keys)
    block_indices = [np.flatnonzero(block_keys == key) for key in unique_blocks]
    if not block_indices:
        raise ValueError("no temporal blocks available")

    per_seed = (a.mean(axis=1) - b.mean(axis=1))
    point = float(per_seed.mean())
    rng = np.random.default_rng(random_seed)
    replicate_effects = np.empty(n_bootstrap, dtype=np.float64)
    for replicate in range(n_bootstrap):
        chosen = rng.integers(0, len(block_indices), size=len(block_indices))
        sampled = np.concatenate([block_indices[index] for index in chosen])
        seed_differences = a[:, sampled].mean(axis=1) - b[:, sampled].mean(axis=1)
        replicate_effects[replicate] = seed_differences.mean()

    alpha = (1.0 - confidence_level) / 2.0
    low, high = np.quantile(replicate_effects, [alpha, 1.0 - alpha])
    return BootstrapReport(
        model_a=model_a,
        model_b=model_b,
        point_difference_a_minus_b=point,
        confidence_interval_low=float(low),
        confidence_interval_high=float(high),
        confidence_level=confidence_level,
        block_length=block_length,
        block_count=len(unique_blocks),
        bootstrap_replicates=n_bootstrap,
        per_seed_differences=tuple(float(value) for value in per_seed),
        seed_difference_std=float(np.std(per_seed, ddof=1)) if per_seed.size > 1 else 0.0,
    )


def collect_model_errors(
    model: torch.nn.Module,
    dataset: ArrayDataset,
    *,
    split: str = "validation",
    batch_size: int = 256,
    device: str | torch.device = "cpu",
) -> WindowErrorSet:
    """Stream predictions; bootstrap the configured primary channel and retain secondary means.

    The test split remains protected: asking for split='test' delegates to
    ArrayDataset.iter_batches and therefore requires its preregistration gate.
    """
    import torch
    target_device = torch.device(device)
    try:
        primary_channel_index = dataset.channels.index(dataset.config.primary_channel)
    except ValueError as exc:
        raise ValueError("configured primary_channel is absent from dataset channel order") from exc
    model.to(target_device)
    model.eval()
    origins: list[np.ndarray] = []
    primary: list[np.ndarray] = []
    at15: list[np.ndarray] = []
    at30: list[np.ndarray] = []
    at60: list[np.ndarray] = []
    channel_error_sum = np.zeros(len(dataset.channels), dtype=np.float64)
    channel_window_count = 0
    for batch in dataset.iter_batches(split, batch_size=batch_size):
        bundle = InputBundle(
            x=torch.as_tensor(batch.inputs.x, device=target_device, dtype=torch.float32),
            seasonal=torch.as_tensor(batch.inputs.seasonal, device=target_device, dtype=torch.float32),
            calendar=torch.as_tensor(batch.inputs.calendar, device=target_device, dtype=torch.float32),
        )
        target = torch.as_tensor(batch.target, device=target_device, dtype=torch.float32)
        with torch.no_grad():
            prediction = model(bundle)
        if prediction.shape != target.shape or prediction.shape[1] < 60:
            raise ValueError("model output must match [batch, horizon>=60, channels] target shape")
        if not torch.isfinite(prediction).all():
            raise FloatingPointError("model produced non-finite predictions")
        absolute = torch.abs(prediction - target)
        per_channel = absolute[:, 14:60, :].mean(dim=1)
        origins.append(batch.origin_indices.copy())
        primary.append(per_channel[:, primary_channel_index].cpu().numpy())
        at15.append(absolute[:, 14, primary_channel_index].cpu().numpy())
        at30.append(absolute[:, 29, primary_channel_index].cpu().numpy())
        at60.append(absolute[:, 59, primary_channel_index].cpu().numpy())
        channel_error_sum += per_channel.sum(dim=0).cpu().numpy()
        channel_window_count += int(per_channel.shape[0])
    if not origins:
        raise ValueError(f"no valid windows available in {split} split")
    return WindowErrorSet(
        origin_indices=np.concatenate(origins),
        primary_mae=np.concatenate(primary),
        mae_at_15=np.concatenate(at15),
        mae_at_30=np.concatenate(at30),
        mae_at_60=np.concatenate(at60),
        primary_channel_index=primary_channel_index,
        mae_15_60_by_channel=channel_error_sum / channel_window_count,
    )
