"""Synthetic control for event-driven context retention in shared recurrence.

This is a narrow mechanism probe, not an M1 architecture decision. One GRUCell
is reused at every step. The hidden state carries the current position and,
in event mode, must also retain the active direction between context-change
events. No positional encoding, loop cap, halting rule, or early-exit objective
is present.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import time
from pathlib import Path
from typing import Any, Literal, Sequence

import torch
from torch import Tensor, nn
from torch.nn import functional as F

Mode = Literal["event", "direct"]
Supervision = Literal["dense", "final"]


class ContextSwitchRNN(nn.Module):
    """One shared GRUCell; event tokens update a context held in hidden state."""

    def __init__(
        self, n_positions: int = 13, hidden_dim: int = 64, mode: Mode = "event"
    ) -> None:
        super().__init__()
        if n_positions < 3 or hidden_dim < 8 or mode not in ("event", "direct"):
            raise ValueError("invalid model configuration")
        self.n_positions = int(n_positions)
        self.hidden_dim = int(hidden_dim)
        self.mode: Mode = mode
        self.position_encoder = nn.Linear(self.n_positions, self.hidden_dim)
        self.context_encoder = nn.Embedding(3 if mode == "event" else 2, self.hidden_dim)
        self.shared_cell = nn.GRUCell(self.hidden_dim, self.hidden_dim)
        self.readout = nn.Linear(self.hidden_dim, self.n_positions)

    def forward(
        self, start_index: Tensor, context_tokens: Tensor, *, return_trace: bool = False
    ) -> Tensor | tuple[Tensor, Tensor]:
        if start_index.ndim != 1 or context_tokens.ndim != 2:
            raise ValueError("expected start_index [batch] and context_tokens [batch,time]")
        if context_tokens.shape[0] != start_index.shape[0] or context_tokens.shape[1] < 1:
            raise ValueError("context token batch/time dimensions do not match")
        if start_index.dtype != torch.long or context_tokens.dtype != torch.long:
            raise ValueError("start_index and context_tokens must use torch.long")
        if torch.any((start_index < 0) | (start_index >= self.n_positions)):
            raise ValueError("start position outside configured ring")
        max_token = 2 if self.mode == "event" else 1
        if torch.any((context_tokens < 0) | (context_tokens > max_token)):
            raise ValueError("context token outside the selected mode vocabulary")

        hidden = torch.tanh(
            self.position_encoder(F.one_hot(start_index, self.n_positions).to(torch.float32))
        )
        logits_by_step: list[Tensor] = []
        states_by_step: list[Tensor] = []
        for step in range(context_tokens.shape[1]):
            embedded_event = self.context_encoder(context_tokens[:, step])
            hidden = self.shared_cell(embedded_event, hidden)
            logits_by_step.append(self.readout(hidden))
            if return_trace:
                states_by_step.append(hidden)

        logits = torch.stack(logits_by_step, dim=1)
        if not return_trace:
            return logits
        return logits, torch.stack(states_by_step, dim=1)


def sample_context_batch(
    batch_size: int,
    length: int,
    n_positions: int,
    generator: torch.Generator,
    *,
    mode: Mode = "event",
    switch_probability: float = 0.15,
) -> tuple[Tensor, Tensor, Tensor, Tensor]:
    """Generate ring-state targets with Markov direction changes.

    Event mode: token 0 means KEEP; 1/2 mean SET_FORWARD/SET_BACKWARD.
    Direct mode: the active direction is supplied at every step (upper-bound
    information control). A switch always flips direction, so the configured
    probability is the actual per-step switch probability.
    """
    if batch_size < 1 or length < 1 or n_positions < 3:
        raise ValueError("batch_size, length and n_positions must be positive")
    if mode not in ("event", "direct") or not 0.0 <= switch_probability <= 1.0:
        raise ValueError("invalid mode or switch_probability")

    start = torch.randint(n_positions, (batch_size,), generator=generator)
    directions = torch.empty((batch_size, length), dtype=torch.long)
    directions[:, 0] = torch.randint(2, (batch_size,), generator=generator)
    for step in range(1, length):
        flip = torch.rand(batch_size, generator=generator) < switch_probability
        directions[:, step] = torch.where(
            flip, 1 - directions[:, step - 1], directions[:, step - 1]
        )

    if mode == "event":
        tokens = torch.zeros((batch_size, length), dtype=torch.long)
        tokens[:, 0] = 1 + directions[:, 0]
        if length > 1:
            changed = directions[:, 1:] != directions[:, :-1]
            tokens[:, 1:] = torch.where(
                changed, 1 + directions[:, 1:], torch.zeros_like(directions[:, 1:])
            )
    else:
        tokens = directions.clone()

    movement = torch.where(directions == 0, 1, -1)
    targets = (start[:, None] + torch.cumsum(movement, dim=1)) % n_positions
    return start, tokens, targets, directions


def train_model(
    *,
    seed: int,
    mode: Mode = "event",
    supervision: Supervision = "dense",
    steps: int = 600,
    train_depth: int = 16,
    batch_size: int = 128,
    n_positions: int = 13,
    hidden_dim: int = 64,
    learning_rate: float = 0.003,
    eval_batch_size: int = 256,
    eval_lengths: Sequence[int] = (16, 32, 64, 128),
    eval_switch_rates: Sequence[float] = (0.05, 0.15, 0.35, 0.60),
) -> tuple[ContextSwitchRNN, dict[str, Any]]:
    if steps < 1 or train_depth < 1 or supervision not in ("dense", "final"):
        raise ValueError("invalid training configuration")
    torch.manual_seed(seed)
    generator = torch.Generator(device="cpu").manual_seed(seed + 1000)
    model = ContextSwitchRNN(n_positions, hidden_dim, mode)
    initial = {key: value.detach().clone() for key, value in model.state_dict().items()}
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=0.0)
    baseline_generator = torch.Generator(device="cpu").manual_seed(seed + 9000)
    baseline_start, baseline_tokens, baseline_targets, _ = sample_context_batch(
        eval_batch_size, train_depth, n_positions, baseline_generator,
        mode=mode, switch_probability=0.15,
    )
    model.eval()
    with torch.no_grad():
        baseline_logits = model(baseline_start, baseline_tokens)
        assert isinstance(baseline_logits, Tensor)
        no_update_accuracy = float(
            (baseline_logits.argmax(dim=-1) == baseline_targets).to(torch.float32).mean()
        )
        no_update_loss = float(
            F.cross_entropy(
                baseline_logits.reshape(-1, n_positions), baseline_targets.reshape(-1)
            )
        )

    previous_threads = torch.get_num_threads()
    torch.set_num_threads(1)
    started = time.perf_counter()
    try:
        model.train()
        final_loss = float("nan")
        gradient_norm_sum = 0.0
        gradient_norm_max = 0.0
        for _ in range(steps):
            start, tokens, targets, _ = sample_context_batch(
                batch_size, train_depth, n_positions, generator,
                mode=mode, switch_probability=0.15,
            )
            logits = model(start, tokens)
            assert isinstance(logits, Tensor)
            if supervision == "dense":
                loss = F.cross_entropy(
                    logits.reshape(-1, n_positions), targets.reshape(-1)
                )
            else:
                loss = F.cross_entropy(logits[:, -1, :], targets[:, -1])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            gradient_norm = math.sqrt(sum(
                float(torch.sum(parameter.grad.detach() ** 2))
                for parameter in model.parameters() if parameter.grad is not None
            ))
            gradient_norm_sum += gradient_norm
            gradient_norm_max = max(gradient_norm_max, gradient_norm)
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            final_loss = float(loss.detach())

        training_seconds = time.perf_counter() - started
        model.eval()
        squared_delta = 0.0
        changed_tensors = 0
        for key, value in model.state_dict().items():
            delta = value.detach() - initial[key]
            squared_delta += float(torch.sum(delta * delta))
            changed_tensors += int(bool(torch.any(delta != 0)))

        metrics: dict[str, Any] = {}
        with torch.no_grad():
            for switch_rate in eval_switch_rates:
                for length in eval_lengths:
                    start, tokens, targets, _ = sample_context_batch(
                        eval_batch_size, int(length), n_positions, generator,
                        mode=mode, switch_probability=float(switch_rate),
                    )
                    logits = model(start, tokens)
                    assert isinstance(logits, Tensor)
                    correct = (logits.argmax(dim=-1) == targets).to(torch.float32)
                    metrics[f"switch_{switch_rate}_length_{length}"] = {
                        "sequence_step_accuracy": float(correct.mean()),
                        "last_step_accuracy": float(correct[:, -1].mean()),
                        "accuracy_by_step": [
                            round(float(value), 6) for value in correct.mean(dim=0)
                        ],
                    }

            start, tokens, targets, _ = sample_context_batch(
                512, 64, n_positions, generator, mode=mode, switch_probability=0.15
            )
            shuffled = tokens[:, torch.randperm(tokens.shape[1])]
            shuffled_logits = model(start, shuffled)
            assert isinstance(shuffled_logits, Tensor)
            metrics["shuffled_context_order_accuracy"] = float(
                (shuffled_logits.argmax(dim=-1) == targets).to(torch.float32).mean()
            )
            if mode == "event":
                dropped = tokens.clone()
                dropped[:, 1:] = 0
                dropped_logits = model(start, dropped)
                assert isinstance(dropped_logits, Tensor)
                metrics["dropped_change_events_accuracy"] = float(
                    (dropped_logits.argmax(dim=-1) == targets).to(torch.float32).mean()
                )

        report: dict[str, Any] = {
            "schema": "m1.context-switch-recurrence/1",
            "evidence_level": "LOCAL_LINUX_SYNTHETIC_RESEARCH_PROBE",
            "seed": seed,
            "mode": mode,
            "supervision": supervision,
            "training_steps": steps,
            "training_depth": train_depth,
            "training_switch_probability": 0.15,
            "batch_size": batch_size,
            "n_positions": n_positions,
            "hidden_dim": hidden_dim,
            "learning_rate": learning_rate,
            "final_training_loss": final_loss,
            "no_update_accuracy_on_train_distribution": no_update_accuracy,
            "no_update_cross_entropy_on_train_distribution": no_update_loss,
            "mean_preclip_gradient_l2": gradient_norm_sum / steps,
            "max_preclip_gradient_l2": gradient_norm_max,
            "training_seconds": round(training_seconds, 6),
            "parameter_delta_l2": round(math.sqrt(squared_delta), 9),
            "parameter_tensors_changed": changed_tensors,
            "metrics": metrics,
            "python": platform.python_version(),
            "torch": torch.__version__,
            "device": "cpu",
            "limitations": [
                "synthetic ring-state task, not naturalistic cognition",
                "event mode receives explicit context-change events; it does not infer context from raw perception",
                "dense supervision exposes every intermediate target and is easier than final-only supervision",
                "no external data, multimodal perception, persistent world memory, structural growth or continual task sequence",
                "not an M1 architecture decision or user-visible capability",
            ],
        }
        return model, report
    finally:
        torch.set_num_threads(previous_threads)


def save_checkpoint(model: ContextSwitchRNN, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "schema": "m1.context-switch-checkpoint/1",
            "n_positions": model.n_positions,
            "hidden_dim": model.hidden_dim,
            "mode": model.mode,
            "state_dict": model.state_dict(),
        },
        target,
    )


def load_checkpoint(path: str | Path) -> ContextSwitchRNN:
    payload = torch.load(Path(path), map_location="cpu", weights_only=True)
    if payload.get("schema") != "m1.context-switch-checkpoint/1":
        raise ValueError("unsupported context-switch checkpoint schema")
    model = ContextSwitchRNN(
        n_positions=int(payload["n_positions"]),
        hidden_dim=int(payload["hidden_dim"]),
        mode=payload["mode"],
    )
    model.load_state_dict(payload["state_dict"], strict=True)
    model.eval()
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", default="3,7,11")
    parser.add_argument("--mode", choices=("event", "direct"), default="event")
    parser.add_argument("--supervision", choices=("dense", "final"), default="dense")
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--train-depth", type=int, default=16)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path)
    args = parser.parse_args()

    seeds = [int(item.strip()) for item in args.seeds.split(",") if item.strip()]
    if not seeds:
        raise SystemExit("at least one seed is required")
    reports = []
    last_model = None
    for seed in seeds:
        last_model, report = train_model(
            seed=seed, mode=args.mode, supervision=args.supervision,
            steps=args.steps, train_depth=args.train_depth,
        )
        reports.append(report)
    result = {
        "schema": "m1.context-switch-recurrence-experiment/1",
        "evidence_level": "LOCAL_LINUX_SYNTHETIC_RESEARCH_PROBE",
        "seeds": seeds,
        "per_seed": reports,
        "aggregate": {},
        "interpretation": (
            "Event-mode performance measures whether one recurrent hidden state can "
            "retain an active context between sparse change events. Direct mode is an "
            "information-rich control because it supplies the current context every step."
        ),
    }
    metric_keys = [
        key for key in reports[0]["metrics"]
        if isinstance(reports[0]["metrics"][key], dict)
    ]
    for key in metric_keys:
        values = [item["metrics"][key]["sequence_step_accuracy"] for item in reports]
        result["aggregate"][key] = {
            "mean": float(sum(values) / len(values)),
            "values": values,
        }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.checkpoint:
        if len(seeds) != 1 or last_model is None:
            raise SystemExit("--checkpoint requires exactly one seed")
        save_checkpoint(last_model, args.checkpoint)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
