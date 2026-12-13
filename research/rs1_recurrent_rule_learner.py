"""Tiny learned recurrent rule-induction probe; research-only, not runtime code."""
from __future__ import annotations

import numpy as np
import torch
from torch import nn


class SupportConditionedGRU(nn.Module):
    """A shared GRUCell that must retain a rule encoded by support examples."""
    def __init__(self, states: int = 4, hidden: int = 64):
        super().__init__()
        self.states = states
        self.cell = nn.GRUCell(2 * states + 2, hidden)
        self.readout = nn.Linear(hidden, states)

    def forward(self, support: torch.Tensor, query: torch.Tensor, *, reset_query: bool = False):
        h = torch.zeros(support.shape[0], self.cell.hidden_size, device=support.device)
        for i in range(support.shape[1]):
            h = self.cell(support[:, i], h)
        outputs = []
        for i in range(query.shape[1]):
            if reset_query:
                h = torch.zeros_like(h)
            h = self.cell(query[:, i], h)
            outputs.append(self.readout(h))
        return torch.stack(outputs, dim=1)


def sample_batch(batch: int, states: int, horizon: int, seed: int):
    """Generate fresh episodes; the finite four-state rule family may repeat across splits."""
    rng = np.random.default_rng(seed)
    width = 2 * states + 2
    support = np.zeros((batch, states, width), dtype=np.float32)
    query = np.zeros((batch, horizon, width), dtype=np.float32)
    target = np.zeros((batch, horizon), dtype=np.int64)
    for b in range(batch):
        transition = rng.permutation(states)
        order = rng.permutation(states)
        for i, source in enumerate(order):
            support[b, i, source] = 1.0
            support[b, i, states + transition[source]] = 1.0
            support[b, i, 2 * states] = 1.0
        state = int(rng.integers(states))
        for t in range(horizon):
            active = bool(rng.random() >= 0.25)
            query[b, t, state] = 1.0
            query[b, t, 2 * states + 1] = float(active)
            if active:
                state = int(transition[state])
            target[b, t] = state
    return tuple(torch.from_numpy(x) for x in (support, query, target))


def train(seed: int, *, steps: int = 1800, states: int = 4):
    torch.manual_seed(seed)
    model = SupportConditionedGRU(states=states)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.0)
    before = {k: v.detach().clone() for k, v in model.state_dict().items()}
    for step in range(steps):
        support, query, target = sample_batch(64, states, 8, seed * 100_000 + step)
        logits = model(support, query)
        loss = nn.functional.cross_entropy(logits.reshape(-1, states), target.reshape(-1))
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
    delta = sum((model.state_dict()[k] - before[k]).float().pow(2).sum()
                for k in before).sqrt().item()
    return model, float(loss.item()), delta


def evaluate(model: SupportConditionedGRU, seed: int, *, states: int = 4, episodes: int = 256):
    model.eval()
    scores = {}
    with torch.no_grad():
        for horizon in (1, 4, 8, 16, 32, 64):
            support, query, target = sample_batch(
                episodes, states, horizon, seed + horizon * 1000
            )
            pred = model(support, query).argmax(-1)
            scores[horizon] = float((pred == target).float().mean().item())
    return scores
