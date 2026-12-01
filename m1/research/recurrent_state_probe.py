"""A small synthetic probe of state-conditioned shared recurrent computation.

This is a research control, not an M1 architecture implementation.  It uses
one shared GRUCell repeatedly.  A context identifier is encoded only into the
initial hidden state; it is not re-supplied as an input at later recurrent
steps.  The task is a nine-position ring in which that initial state selects
clockwise or counter-clockwise transitions.
"""

from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path
from typing import Any

import torch
from torch import Tensor, nn
from torch.nn import functional as F


class SharedStateRecurrentProbe(nn.Module):
    """One recurrent cell whose shared weights are reused at every depth."""

    def __init__(self, n_positions: int = 9, hidden_dim: int = 32) -> None:
        super().__init__()
        if n_positions < 3:
            raise ValueError("n_positions must be at least 3")
        if hidden_dim < 4:
            raise ValueError("hidden_dim must be at least 4")
        self.n_positions = int(n_positions)
        self.hidden_dim = int(hidden_dim)
        self.position_encoder = nn.Linear(self.n_positions, self.hidden_dim)
        self.context_embedding = nn.Embedding(2, self.hidden_dim)
        self.shared_cell = nn.GRUCell(self.hidden_dim, self.hidden_dim)
        self.readout = nn.Linear(self.hidden_dim, self.n_positions)

    def forward(
        self,
        start: Tensor,
        context: Tensor,
        depth: int,
        *,
        include_context: bool = True,
        return_trace: bool = False,
    ) -> Tensor | tuple[Tensor, Tensor]:
        """Run exactly depth shared recurrent applications.

        context affects only h_0.  When include_context=False the
        counterfactual control removes that initial-state signal entirely.
        There is no architecture-level maximum depth or halting mechanism.
        """
        if not isinstance(depth, int) or depth < 1:
            raise ValueError("depth must be a positive integer")
        if start.ndim != 2 or start.shape[1] != self.n_positions:
            raise ValueError("start must have shape [batch, n_positions]")
        if context.ndim != 1 or context.shape[0] != start.shape[0]:
            raise ValueError("context must have shape [batch]")
        if context.dtype != torch.long:
            raise ValueError("context must use torch.long indices")
        if torch.any((context < 0) | (context > 1)):
            raise ValueError("context values must be 0 or 1")

        encoded_start = torch.tanh(self.position_encoder(start))
        hidden = encoded_start
        if include_context:
            hidden = hidden + self.context_embedding(context)

        logits_by_step: list[Tensor] = []
        states_by_step: list[Tensor] = []
        for _ in range(depth):
            hidden = self.shared_cell(encoded_start, hidden)
            logits_by_step.append(self.readout(hidden))
            if return_trace:
                states_by_step.append(hidden)

        logits = torch.stack(logits_by_step, dim=1)
        if not return_trace:
            return logits
        return logits, torch.stack(states_by_step, dim=1)


def targets_for(start_index: Tensor, context: Tensor, depth: int, n_positions: int) -> Tensor:
    """Clockwise/counter-clockwise targets for each recurrent step."""
    if depth < 1:
        raise ValueError("depth must be positive")
    step = torch.arange(1, depth + 1, device=start_index.device).view(1, -1)
    direction = torch.where(context == 0, 1, -1).view(-1, 1)
    return (start_index.view(-1, 1) + direction * step) % n_positions


def sample_batch(
    batch_size: int,
    n_positions: int,
    depth: int,
    generator: torch.Generator,
) -> tuple[Tensor, Tensor, Tensor]:
    if batch_size < 1:
        raise ValueError("batch_size must be positive")
    start_index = torch.randint(n_positions, (batch_size,), generator=generator)
    context = torch.randint(2, (batch_size,), generator=generator, dtype=torch.long)
    start = F.one_hot(start_index, n_positions).to(torch.float32)
    targets = targets_for(start_index, context, depth, n_positions)
    return start, context, targets


def train_probe(
    *,
    seed: int = 20261201,
    steps: int = 200,
    batch_size: int = 64,
    train_depth: int = 8,
    n_positions: int = 9,
    hidden_dim: int = 32,
    learning_rate: float = 0.01,
) -> tuple[SharedStateRecurrentProbe, dict[str, Any]]:
    """Train the toy task with real BPTT/AdamW updates and report controls."""
    if steps < 1:
        raise ValueError("steps must be positive")
    if train_depth < 1:
        raise ValueError("train_depth must be positive")

    torch.manual_seed(seed)
    generator = torch.Generator(device="cpu").manual_seed(seed + 1)
    model = SharedStateRecurrentProbe(n_positions=n_positions, hidden_dim=hidden_dim)
    initial = {key: value.detach().clone() for key, value in model.state_dict().items()}
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=0.0)
    previous_threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        starts_index = torch.arange(n_positions).repeat_interleave(2)
        contexts = torch.tensor([0, 1] * n_positions, dtype=torch.long)
        starts = F.one_hot(starts_index, n_positions).to(torch.float32)
        expected = targets_for(starts_index, contexts, train_depth, n_positions)
        model.eval()
        with torch.no_grad():
            initial_logits = model(starts, contexts, train_depth)
            assert isinstance(initial_logits, Tensor)
            initial_eval_loss = float(
                F.cross_entropy(initial_logits.reshape(-1, n_positions), expected.reshape(-1))
            )
            initial_accuracy = (initial_logits.argmax(dim=-1) == expected).to(torch.float32).mean(dim=0)

        model.train()
        final_loss = float("nan")
        for _ in range(steps):
            start, context, targets = sample_batch(
                batch_size, n_positions, train_depth, generator
            )
            logits = model(start, context, train_depth)
            assert isinstance(logits, Tensor)
            loss = F.cross_entropy(logits.reshape(-1, n_positions), targets.reshape(-1))
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            final_loss = float(loss.detach())

        model.eval()
        with torch.no_grad():
            logits, states = model(starts, contexts, train_depth, return_trace=True)
            predictions = logits.argmax(dim=-1)
            accuracy = (predictions == expected).to(torch.float32).mean(dim=0)
            final_eval_loss = float(
                F.cross_entropy(logits.reshape(-1, n_positions), expected.reshape(-1))
            )

            paired_predictions = predictions.reshape(n_positions, 2, train_depth)
            counterfactual_disagreement = (
                paired_predictions[:, 0, :] != paired_predictions[:, 1, :]
            ).to(torch.float32).mean(dim=0)
            paired_states = states.reshape(n_positions, 2, train_depth, hidden_dim)
            state_distance = torch.linalg.vector_norm(
                paired_states[:, 0, :, :] - paired_states[:, 1, :, :], dim=-1
            ).mean(dim=0)

            ablated_logits = model(
                starts, contexts, train_depth, include_context=False
            )
            assert isinstance(ablated_logits, Tensor)
            ablated_predictions = ablated_logits.argmax(dim=-1).reshape(
                n_positions, 2, train_depth
            )
            ablation_disagreement = (
                ablated_predictions[:, 0, :] != ablated_predictions[:, 1, :]
            ).to(torch.float32).mean(dim=0)

            extrapolation_logits, extrapolation_states = model(
                starts, contexts, train_depth + 4, return_trace=True
            )
            extrapolation_finite = bool(
                torch.isfinite(extrapolation_logits).all()
                and torch.isfinite(extrapolation_states).all()
            )
            extrapolation_expected = targets_for(
                starts_index, contexts, train_depth + 4, n_positions
            )
            extrapolation_accuracy = (
                extrapolation_logits.argmax(dim=-1) == extrapolation_expected
            ).to(torch.float32).mean(dim=0)

        squared_delta = 0.0
        changed_tensors = 0
        for key, value in model.state_dict().items():
            delta = value.detach() - initial[key]
            squared_delta += float(torch.sum(delta * delta))
            changed_tensors += int(bool(torch.any(delta != 0)))

        report: dict[str, Any] = {
            "schema": "m1.synthetic-recurrent-state-probe/1",
            "evidence_level": "LOCAL_LINUX_SYNTHETIC_RESEARCH_PROBE",
            "task": "same nine-position ring; initial hidden context selects direction",
            "model": "one shared GRUCell reused at every recurrent step",
            "context_delivery": "initial hidden state only; not re-injected at later steps",
            "seed": seed,
            "training_steps": steps,
            "batch_size": batch_size,
            "training_depth": train_depth,
            "evaluation_depth": train_depth,
            "extrapolation_depth": train_depth + 4,
            "initial_eval_loss": round(initial_eval_loss, 9),
            "final_eval_loss": round(final_eval_loss, 9),
            "final_training_loss": final_loss,
            "accuracy_before_training_by_step": [
                round(float(value), 6) for value in initial_accuracy
            ],
            "accuracy_after_training_by_step": [round(float(value), 6) for value in accuracy],
            "accuracy_by_step": [round(float(value), 6) for value in accuracy],
            "extrapolation_accuracy_by_step": [
                round(float(value), 6) for value in extrapolation_accuracy
            ],
            "counterfactual_prediction_disagreement_by_step": [
                round(float(value), 6) for value in counterfactual_disagreement
            ],
            "hidden_state_l2_distance_by_step": [
                round(float(value), 6) for value in state_distance
            ],
            "context_ablation_prediction_disagreement_by_step": [
                round(float(value), 6) for value in ablation_disagreement
            ],
            "parameter_delta_l2": round(squared_delta**0.5, 9),
            "parameter_tensors_changed": changed_tensors,
            "extrapolation_finite": extrapolation_finite,
            "synthetic_only": True,
            "python": platform.python_version(),
            "torch": torch.__version__,
            "device": "cpu",
            "limitations": [
                "single toy task and two discrete context values",
                "no external data, multimodal input, memory, structural growth or continual task sequence",
                "does not validate an M1 production architecture or user-visible capability",
            ],
        }
        return model, report
    finally:
        torch.set_num_threads(previous_threads)


def save_checkpoint(model: SharedStateRecurrentProbe, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "schema": "m1.recurrent-state-probe-checkpoint/1",
            "n_positions": model.n_positions,
            "hidden_dim": model.hidden_dim,
            "state_dict": model.state_dict(),
        },
        target,
    )


def load_checkpoint(path: str | Path) -> SharedStateRecurrentProbe:
    payload = torch.load(Path(path), map_location="cpu", weights_only=True)
    if payload.get("schema") != "m1.recurrent-state-probe-checkpoint/1":
        raise ValueError("unsupported checkpoint schema")
    model = SharedStateRecurrentProbe(
        n_positions=int(payload["n_positions"]),
        hidden_dim=int(payload["hidden_dim"]),
    )
    model.load_state_dict(payload["state_dict"], strict=True)
    model.eval()
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261201)
    parser.add_argument("--steps", type=int, default=200)
    parser.add_argument("--depth", type=int, default=8)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    model, report = train_probe(seed=args.seed, steps=args.steps, train_depth=args.depth)
    if args.checkpoint:
        save_checkpoint(model, args.checkpoint)
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
