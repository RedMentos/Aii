"""Fast, deterministic factorial probe for RS1 recurrent state coverage.

Research-only: separates support-rule cardinality from query rollout length.
No runtime consumer or production model integration is implied.
"""
from __future__ import annotations

import argparse
import json
import time

import torch
from torch import nn


def sample_batch(batch: int, states: int, horizon: int, seed: int):
    """Vectorized episodes with a complete random permutation rule per episode."""
    if batch < 1 or states < 2 or horizon < 1:
        raise ValueError("batch>=1, states>=2 and horizon>=1 are required")
    g = torch.Generator(device="cpu").manual_seed(seed)
    transition = torch.rand((batch, states), generator=g).argsort(-1)
    order = torch.rand((batch, states), generator=g).argsort(-1)
    support = torch.zeros(batch, states, 2 * states + 2)
    rows = torch.arange(batch)[:, None]
    slots = torch.arange(states)[None, :]
    support[rows, slots, order] = 1.0
    support[rows, slots, states + transition.gather(1, order)] = 1.0
    support[:, :, 2 * states] = 1.0

    state = torch.randint(states, (batch,), generator=g)
    query = torch.zeros(batch, horizon, 2 * states + 2)
    target = torch.empty(batch, horizon, dtype=torch.long)
    for t in range(horizon):
        active = torch.rand(batch, generator=g) >= 0.25
        query[:, t].scatter_(1, state[:, None], 1.0)
        query[:, t, 2 * states + 1] = active.float()
        mapped = transition.gather(1, state[:, None]).squeeze(1)
        state = torch.where(active, mapped, state)
        target[:, t] = state
    return support, query, target


class SupportConditionedGRU(nn.Module):
    def __init__(self, states: int, hidden: int = 128):
        super().__init__()
        self.states = states
        self.cell = nn.GRUCell(2 * states + 2, hidden)
        self.readout = nn.Linear(hidden, states)

    def forward(self, support: torch.Tensor, query: torch.Tensor):
        h = torch.zeros(support.shape[0], self.cell.hidden_size)
        for token in support.unbind(1):
            h = self.cell(token, h)
        outputs = []
        for token in query.unbind(1):
            h = self.cell(token, h)
            outputs.append(self.readout(h))
        return torch.stack(outputs, dim=1)


def run_cell(states: int, seed: int, steps: int = 1800, hidden: int = 128):
    torch.manual_seed(seed)
    model = SupportConditionedGRU(states, hidden)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.0)
    before = {k: v.detach().clone() for k, v in model.state_dict().items()}
    started = time.monotonic()
    for step in range(steps):
        support, query, target = sample_batch(64, states, 8, seed * 100_000 + step)
        logits = model(support, query)
        loss = nn.functional.cross_entropy(logits.flatten(0, 1), target.flatten())
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
    delta = sum((model.state_dict()[k] - before[k]).float().square().sum()
                for k in before).sqrt().item()
    model.eval()
    accuracy = {}
    with torch.no_grad():
        for horizon in (8, 64):
            support, query, target = sample_batch(256, states, horizon, seed + 91_000 + horizon)
            accuracy[str(horizon)] = (model(support, query).argmax(-1) == target).float().mean().item()
    return {"states": states, "seed": seed, "steps": steps, "hidden": hidden,
            "loss": float(loss.item()), "parameter_delta_l2": delta,
            "accuracy_by_query_horizon": accuracy,
            "train_seconds": time.monotonic() - started}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=1800)
    parser.add_argument("--seed", type=int, default=71)
    parser.add_argument("--hidden", type=int, default=128)
    args = parser.parse_args()
    torch.set_num_threads(1)
    results = [run_cell(s, args.seed, args.steps, args.hidden) for s in (4, 8)]
    print(json.dumps({"evidence": "LOCAL_LINUX_SYNTHETIC_RESEARCH_ONLY",
                      "cells": results}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
