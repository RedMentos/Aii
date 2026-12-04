"""State transplant controls for event-driven shared recurrence (synthetic only)."""
from __future__ import annotations

import torch
from torch import Tensor, nn
from torch.nn import functional as F


class EventStateRNN(nn.Module):
    """One GRUCell reused; hidden state carries position and active direction."""
    def __init__(self, positions: int = 13, hidden: int = 48):
        super().__init__()
        self.positions, self.hidden = positions, hidden
        self.start = nn.Linear(positions, hidden)
        self.events = nn.Embedding(3, hidden)  # KEEP, SET_FORWARD, SET_BACKWARD
        self.cell = nn.GRUCell(hidden, hidden)
        self.readout = nn.Linear(hidden, positions)

    def initial(self, start_index: Tensor) -> Tensor:
        x = F.one_hot(start_index, self.positions).to(torch.float32)
        return torch.tanh(self.start(x))

    def step(self, state: Tensor, event: Tensor) -> tuple[Tensor, Tensor]:
        state = self.cell(self.events(event), state)
        return state, self.readout(state)

    def run(self, start_index: Tensor, events: Tensor, *, initial_state: Tensor | None = None,
            return_states: bool = False):
        if events.ndim != 2 or events.shape[1] < 1:
            raise ValueError("events must have shape [batch, positive_time]")
        if start_index.ndim != 1 or start_index.shape[0] != events.shape[0]:
            raise ValueError("start_index batch must match events")
        if events.dtype != torch.long or start_index.dtype != torch.long:
            raise ValueError("indices must use torch.long")
        if torch.any((events < 0) | (events > 2)):
            raise ValueError("event outside KEEP/SET vocabulary")
        state = self.initial(start_index) if initial_state is None else initial_state
        if state.shape != (events.shape[0], self.hidden):
            raise ValueError("initial_state has wrong shape")
        logits, states = [], []
        for t in range(events.shape[1]):
            state, out = self.step(state, events[:, t])
            logits.append(out)
            if return_states:
                states.append(state)
        result = torch.stack(logits, 1)
        return (result, torch.stack(states, 1)) if return_states else result


def sample(batch: int, length: int, positions: int, generator: torch.Generator,
           switch_p: float = 0.15):
    if batch < 1 or length < 1 or positions < 3 or not 0 <= switch_p <= 1:
        raise ValueError("invalid sample dimensions or switch probability")
    start = torch.randint(positions, (batch,), generator=generator)
    direction = torch.empty(batch, length, dtype=torch.long)
    direction[:, 0] = torch.randint(2, (batch,), generator=generator)
    for t in range(1, length):
        flip = torch.rand(batch, generator=generator) < switch_p
        direction[:, t] = torch.where(flip, 1 - direction[:, t - 1], direction[:, t - 1])
    events = torch.zeros(batch, length, dtype=torch.long)
    events[:, 0] = 1 + direction[:, 0]
    if length > 1:
        changed = direction[:, 1:] != direction[:, :-1]
        events[:, 1:] = torch.where(changed, 1 + direction[:, 1:], 0)
    moves = torch.where(direction == 0, 1, -1)
    targets = (start[:, None] + moves.cumsum(1)) % positions
    return start, events, targets


def train(seed: int = 23, steps: int = 500, depth: int = 16):
    if steps < 1 or depth < 1:
        raise ValueError("steps and depth must be positive")
    torch.manual_seed(seed)
    generator = torch.Generator().manual_seed(seed + 100)
    model = EventStateRNN()
    before = {k: v.detach().clone() for k, v in model.state_dict().items()}
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003, weight_decay=0.0)
    previous_threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        for _ in range(steps):
            start, events, targets = sample(128, depth, 13, generator)
            logits = model.run(start, events)
            loss = F.cross_entropy(logits.reshape(-1, 13), targets.reshape(-1))
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
        delta = sum(float(((v - before[k]) ** 2).sum())
                    for k, v in model.state_dict().items()) ** 0.5
        return model, {"parameter_delta_l2": delta, "final_loss": float(loss.detach())}
    finally:
        torch.set_num_threads(previous_threads)


def transplant_metrics(model: EventStateRNN, seed: int = 71, prefix: int = 8, suffix: int = 16):
    """Transfer a prefix state into a same-event suffix; compare with reset."""
    generator = torch.Generator().manual_seed(seed)
    start = torch.randint(13, (256,), generator=generator)
    direction_a = torch.randint(2, (256,), generator=generator)
    direction_b = 1 - direction_a
    events_a = torch.zeros(256, prefix, dtype=torch.long)
    events_b = torch.zeros_like(events_a)
    events_a[:, 0] = 1 + direction_a
    events_b[:, 0] = 1 + direction_b
    suffix_events = torch.zeros(256, suffix, dtype=torch.long)  # no new context event
    with torch.no_grad():
        _, trace_a = model.run(start, events_a, return_states=True)
        _, trace_b = model.run(start, events_b, return_states=True)
        state_a, state_b = trace_a[:, -1], trace_b[:, -1]
        out_a = model.run(start, suffix_events, initial_state=state_a)
        out_b = model.run(start, suffix_events, initial_state=state_b)
        reset = model.run(start, suffix_events, initial_state=model.initial(start))
        d_a = torch.where(direction_a == 0, 1, -1)
        d_b = torch.where(direction_b == 0, 1, -1)
        steps = torch.arange(1, suffix + 1).view(1, -1)
        target_a = (start[:, None] + d_a[:, None] * (prefix + steps)) % 13
        target_b = (start[:, None] + d_b[:, None] * (prefix + steps)) % 13
        acc_a = (out_a.argmax(-1) == target_a).float().mean().item()
        acc_b = (out_b.argmax(-1) == target_b).float().mean().item()
        reset_acc = (reset.argmax(-1) == target_a).float().mean().item()
        hidden_gap = torch.linalg.vector_norm(state_a - state_b, dim=-1).mean().item()
    return {
        "source_a_continuation_accuracy": acc_a,
        "source_b_continuation_accuracy": acc_b,
        "reset_state_accuracy_on_a": reset_acc,
        "prefix_hidden_l2_gap": hidden_gap,
    }
