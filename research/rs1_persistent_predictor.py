"""Research-only persistent recurrent transition learner for RS1-0b.

This is a small experimental substrate, not a product runtime or a JEPA model.
It makes the state that must survive episodes explicit: predictor parameters,
optimizer state, replay tensors and update count.
"""
from __future__ import annotations

import copy
import os
import tempfile
from pathlib import Path
from typing import Iterable

import torch
from torch import nn


class RecurrentTransitionModel(nn.Module):
    def __init__(self, input_size: int, hidden_size: int, output_size: int):
        super().__init__()
        if min(input_size, hidden_size, output_size) < 1:
            raise ValueError("all dimensions must be positive")
        self.cell = nn.GRUCell(input_size, hidden_size)
        self.readout = nn.Linear(hidden_size, output_size)

    def forward(self, sequence: torch.Tensor) -> torch.Tensor:
        if sequence.ndim != 3:
            raise ValueError("sequence must have shape [batch, time, input]")
        batch, steps, _ = sequence.shape
        h = sequence.new_zeros((batch, self.cell.hidden_size))
        outputs = []
        for token in sequence.unbind(dim=1):
            h = self.cell(token, h)
            outputs.append(self.readout(h))
        if not outputs:
            return sequence.new_empty((batch, 0, self.readout.out_features))
        return torch.stack(outputs, dim=1)


class PersistentTransitionLearner:
    """Small replay-backed learner with explicit checkpoint persistence.

    Inputs/targets are transition sequences [B,T,D]. Checkpoints are trusted
    local artifacts only; never load files supplied by an untrusted source.
    """

    SCHEMA = "rs1.persistent-transition-learner/1"

    def __init__(
        self,
        input_size: int,
        hidden_size: int,
        output_size: int,
        *,
        learning_rate: float = 1e-3,
        replay_capacity: int = 128,
        replay_batch_size: int = 8,
        seed: int = 0,
    ):
        if replay_capacity < 1 or replay_batch_size < 1:
            raise ValueError("replay capacity and batch size must be positive")
        torch.manual_seed(seed)
        self.model = RecurrentTransitionModel(input_size, hidden_size, output_size)
        self.optimizer = torch.optim.AdamW(self.model.parameters(), lr=learning_rate)
        self.replay_capacity = replay_capacity
        self.replay_batch_size = replay_batch_size
        self.replay: list[tuple[torch.Tensor, torch.Tensor]] = []
        self.update_count = 0

    def predict(self, inputs: torch.Tensor) -> torch.Tensor:
        self.model.eval()
        with torch.no_grad():
            return self.model(inputs)

    def observe(self, inputs: torch.Tensor, targets: torch.Tensor) -> float:
        if inputs.ndim != 3 or targets.ndim != 3:
            raise ValueError("inputs and targets must be [batch, time, feature]")
        if inputs.shape[:2] != targets.shape[:2]:
            raise ValueError("input and target batch/time dimensions must match")
        if inputs.shape[0] < 1 or inputs.shape[1] < 1:
            raise ValueError("empty batches and sequences are not supported")
        if inputs.shape[-1] != self.model.cell.input_size:
            raise ValueError("input feature dimension does not match model")
        if targets.shape[-1] != self.model.readout.out_features:
            raise ValueError("target feature dimension does not match model")
        if not torch.isfinite(inputs).all() or not torch.isfinite(targets).all():
            raise ValueError("non-finite training data rejected")

        self.replay.append((inputs.detach().cpu().clone(), targets.detach().cpu().clone()))
        self.replay = self.replay[-self.replay_capacity :]
        pairs = self.replay[-self.replay_batch_size :]
        x = torch.cat([p[0] for p in pairs], dim=0)
        y = torch.cat([p[1] for p in pairs], dim=0)

        self.model.train()
        self.optimizer.zero_grad(set_to_none=True)
        prediction = self.model(x)
        loss = torch.nn.functional.mse_loss(prediction, y)
        loss.backward()
        self.optimizer.step()
        self.update_count += 1
        return float(loss.detach().item())

    def save(self, path: str | os.PathLike[str]) -> None:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema": self.SCHEMA,
            "model": self.model.state_dict(),
            "optimizer": self.optimizer.state_dict(),
            "replay": self.replay,
            "replay_capacity": self.replay_capacity,
            "replay_batch_size": self.replay_batch_size,
            "update_count": self.update_count,
        }
        fd, temporary = tempfile.mkstemp(
            prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
        )
        try:
            with os.fdopen(fd, "wb") as stream:
                torch.save(payload, stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
            dir_fd = os.open(destination.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except Exception:
            try:
                os.unlink(temporary)
            except FileNotFoundError:
                pass
            raise

    def load(self, path: str | os.PathLike[str]) -> None:
        # weights_only=True prevents arbitrary Python object deserialization.
        payload = torch.load(path, map_location="cpu", weights_only=True)
        if payload.get("schema") != self.SCHEMA:
            raise ValueError("unsupported checkpoint schema")
        if int(payload.get("replay_capacity", 0)) != self.replay_capacity:
            raise ValueError("checkpoint replay capacity mismatch")
        if int(payload.get("replay_batch_size", 0)) != self.replay_batch_size:
            raise ValueError("checkpoint replay batch size mismatch")
        replay = payload["replay"]
        if not isinstance(replay, list) or len(replay) > self.replay_capacity:
            raise ValueError("invalid replay state")
        for pair in replay:
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError("invalid replay entry")
            x, y = pair
            if not isinstance(x, torch.Tensor) or not isinstance(y, torch.Tensor):
                raise ValueError("invalid replay tensors")
            if x.ndim != 3 or y.ndim != 3 or x.shape[:2] != y.shape[:2]:
                raise ValueError("invalid replay tensor shapes")
            if x.shape[0] < 1 or x.shape[1] < 1:
                raise ValueError("invalid empty replay tensor")
            if x.shape[-1] != self.model.cell.input_size:
                raise ValueError("invalid replay input feature dimension")
            if y.shape[-1] != self.model.readout.out_features:
                raise ValueError("invalid replay target feature dimension")
            if not torch.isfinite(x).all() or not torch.isfinite(y).all():
                raise ValueError("non-finite replay data rejected")
        update_count = int(payload["update_count"])
        if update_count < 0:
            raise ValueError("invalid update count")

        # Stage all deserialization into detached candidates. A malformed
        # optimizer/model payload must not partially mutate the live learner.
        candidate_model = copy.deepcopy(self.model)
        candidate_optimizer = torch.optim.AdamW(candidate_model.parameters())
        candidate_model.load_state_dict(payload["model"], strict=True)
        candidate_optimizer.load_state_dict(payload["optimizer"])
        self.model = candidate_model
        self.optimizer = candidate_optimizer
        self.replay = [(x.cpu(), y.cpu()) for x, y in replay]
        self.update_count = update_count
