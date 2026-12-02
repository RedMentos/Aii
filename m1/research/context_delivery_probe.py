"""Synthetic context-delivery and recurrence-retention probe; not an M1 architecture decision."""
from __future__ import annotations
import argparse, json, math, platform
from pathlib import Path
import torch
from torch import Tensor, nn
from torch.nn import functional as F

N = 9
CYCLE = (0, 2, 4, 6, 8, 1, 3, 5, 7)
POS = {x: i for i, x in enumerate(CYCLE)}
TABLE = (
    tuple((x + 1) % N for x in range(N)),
    tuple((x - 1) % N for x in range(N)),
    tuple(CYCLE[(POS[x] + 1) % N] for x in range(N)),
    tuple(CYCLE[(POS[x] - 1) % N] for x in range(N)),
)
CONTEXTS = ("ring_forward", "ring_reverse", "permuted_forward", "permuted_reverse")


def targets_for(start: Tensor, context: Tensor, depth: int) -> Tensor:
    if type(depth) is not int or depth < 1:
        raise ValueError("depth must be positive")
    if start.ndim != 1 or context.shape != start.shape or start.dtype != torch.long or context.dtype != torch.long:
        raise ValueError("start/context must be matching rank-1 long tensors")
    if torch.any((start < 0) | (start >= N)) or torch.any((context < 0) | (context >= 4)):
        raise ValueError("start/context out of range")
    table = torch.tensor(TABLE, dtype=torch.long, device=start.device)
    state, out = start, []
    for _ in range(depth):
        state = table[context, state]
        out.append(state)
    return torch.stack(out, 1)


class ContextProbe(nn.Module):
    """One GRUCell shared at every step; context is injected initially or each step."""

    def __init__(self, hidden: int = 48):
        super().__init__()
        if type(hidden) is not int or hidden < 8:
            raise ValueError("hidden must be >= 8")
        self.hidden = hidden
        self.encoder = nn.Linear(N, hidden)
        self.context = nn.Embedding(4, hidden)
        self.cell = nn.GRUCell(hidden, hidden)
        self.readout = nn.Linear(hidden, N)

    def forward(
        self,
        x: Tensor,
        context: Tensor,
        depth: int,
        *,
        delivery: str = "initial",
        include_context: bool = True,
        trace: bool = False,
    ):
        if delivery not in {"initial", "per_step"}:
            raise ValueError("unknown context delivery")
        if type(depth) is not int or depth < 1:
            raise ValueError("depth must be positive")
        if x.ndim != 2 or x.shape[1] != N or context.shape != (x.shape[0],) or context.dtype != torch.long:
            raise ValueError("invalid input shape/dtype")
        if torch.any((context < 0) | (context >= 4)):
            raise ValueError("context out of range")
        encoded = torch.tanh(self.encoder(x))
        cue = self.context(context) if include_context else torch.zeros_like(encoded)
        state = encoded + cue if delivery == "initial" else encoded
        logits, states = [], []
        for _ in range(depth):
            inp = encoded if delivery == "initial" else encoded + cue
            state = self.cell(inp, state)
            logits.append(self.readout(state))
            if trace:
                states.append(state)
        out = torch.stack(logits, 1)
        return (out, torch.stack(states, 1)) if trace else out


def eval_depths(model: ContextProbe, delivery: str, upto: int = 16):
    acc, losses = [], []
    model.eval()
    with torch.no_grad():
        for depth in range(1, upto + 1):
            starts = torch.arange(N).repeat_interleave(4)
            contexts = torch.arange(4).repeat(N)
            x = F.one_hot(starts, N).float()
            y = targets_for(starts, contexts, depth)
            z = model(x, contexts, depth, delivery=delivery)
            acc.append(float((z.argmax(-1) == y).float().mean()))
            losses.append(float(F.cross_entropy(z.reshape(-1, N), y.reshape(-1))))
    return acc, losses


def train_condition(
    delivery: str,
    horizon: str,
    *,
    seed: int = 20261202,
    steps: int = 400,
    hidden: int = 48,
):
    if delivery not in {"initial", "per_step"} or horizon not in {"fixed", "jitter"}:
        raise ValueError("invalid experiment condition")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be positive")
    torch.manual_seed(seed)
    data_rng = torch.Generator().manual_seed(seed + 1)
    depth_rng = torch.Generator().manual_seed(seed + 2)
    model = ContextProbe(hidden)
    before = {k: v.detach().clone() for k, v in model.state_dict().items()}
    opt = torch.optim.AdamW(model.parameters(), lr=.01, weight_decay=0)
    hist, grad_sum, grad_steps, last_loss = {}, 0., 0, 0.
    old_threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        for _ in range(steps):
            depth = 8 if horizon == "fixed" else int(torch.randint(4, 9, (1,), generator=depth_rng))
            hist[str(depth)] = hist.get(str(depth), 0) + 1
            starts = torch.randint(N, (64,), generator=data_rng)
            contexts = torch.randint(4, (64,), generator=data_rng)
            x = F.one_hot(starts, N).float()
            y = targets_for(starts, contexts, depth)
            z = model(x, contexts, depth, delivery=delivery)
            loss = F.cross_entropy(z.reshape(-1, N), y.reshape(-1))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            grad_norm = float(torch.nn.utils.clip_grad_norm_(model.parameters(), 1.))
            grad_sum += grad_norm
            grad_steps += int(grad_norm > 0)
            opt.step()
            last_loss = float(loss.detach())
        accuracy, losses = eval_depths(model, delivery)
        delta2, changed = 0., 0
        for key, value in model.state_dict().items():
            delta = value.detach() - before[key]
            delta2 += float((delta * delta).sum())
            changed += int(bool(torch.any(delta != 0)))
        starts = torch.arange(N).repeat_interleave(4)
        contexts = torch.arange(4).repeat(N)
        x = F.one_hot(starts, N).float()
        with torch.no_grad():
            _, normal = model(x, contexts, 8, delivery=delivery, trace=True)
            _, ablated = model(x, torch.zeros_like(contexts), 8, delivery=delivery, trace=True)
        normal = normal.reshape(N, 4, 8, hidden)
        ablated = ablated.reshape(N, 4, 8, hidden)
        ablation_equal = all(torch.equal(ablated[:, 0], ablated[:, i]) for i in range(1, 4))
        state_distance = {
            "ring_direction": [
                float(torch.linalg.vector_norm(normal[:, 0, t] - normal[:, 1, t], dim=-1).mean())
                for t in range(8)
            ],
            "permuted_direction": [
                float(torch.linalg.vector_norm(normal[:, 2, t] - normal[:, 3, t], dim=-1).mean())
                for t in range(8)
            ],
            "family": [
                float(torch.linalg.vector_norm(normal[:, 0, t] - normal[:, 2, t], dim=-1).mean())
                for t in range(8)
            ],
        }
        return model, {
            "delivery": delivery,
            "horizon": horizon,
            "steps": steps,
            "depth_histogram": hist,
            "accuracy_by_depth": accuracy,
            "loss_by_depth": losses,
            "last_train_loss": last_loss,
            "parameter_delta_l2": math.sqrt(delta2),
            "parameter_tensors_changed": changed,
            "mean_gradient_norm": grad_sum / steps,
            "nonzero_gradient_steps": grad_steps,
            "context_ablation_equal": ablation_equal,
            "context_state_l2": state_distance,
            "evidence": "LOCAL_LINUX_SYNTHETIC_RESEARCH_PROBE",
            "python": platform.python_version(),
            "torch": torch.__version__,
            "device": "cpu",
        }
    finally:
        torch.set_num_threads(old_threads)



def continue_from_state(model: ContextProbe, x: Tensor, state: Tensor, depth: int,
                        context: Tensor | None = None):
    """Continue from a supplied hidden state, optionally re-injecting context."""
    if type(depth) is not int or depth < 1:
        raise ValueError("depth must be positive")
    encoded = torch.tanh(model.encoder(x))
    cue = model.context(context) if context is not None else None
    logits = []
    with torch.no_grad():
        for _ in range(depth):
            cell_input = encoded if cue is None else encoded + cue
            state = model.cell(cell_input, state)
            logits.append(model.readout(state))
    return torch.stack(logits, 1)


def state_swap_condition(delivery: str, *, seed: int = 20261202,
                         steps: int = 400, prefix: int = 4, suffix: int = 4):
    """Test whether a context-bearing prefix state can continue without re-cueing."""
    model, _ = train_condition(delivery, "fixed", seed=seed, steps=steps)
    model.eval()
    starts = torch.arange(N).repeat_interleave(4)
    contexts = torch.arange(4).repeat(N)
    x = F.one_hot(starts, N).float()
    with torch.no_grad():
        _, trace = model(x, contexts, prefix, delivery=delivery, trace=True)
    states = trace[:, -1, :].reshape(N, 4, model.hidden)

    total = source_ok = target_ok = wrong_start_ok = redirect = reinjected_ok = 0
    for start in range(N):
        x_now = x[start * 4:start * 4 + 1]
        wrong_start = (start + 1) % N
        for source_context in range(4):
            for target_context in range(4):
                if source_context == target_context:
                    continue
                source_state = states[start, source_context:source_context + 1]
                target_state = states[start, target_context:target_context + 1]
                source_prediction = continue_from_state(model, x_now, source_state, suffix)[0].argmax(-1)
                target_prediction = continue_from_state(model, x_now, target_state, suffix)[0].argmax(-1)
                wrong_prediction = continue_from_state(
                    model, x_now, states[wrong_start, source_context:source_context + 1], suffix
                )[0].argmax(-1)
                source_expected = targets_for(
                    torch.tensor([start]), torch.tensor([source_context]), prefix + suffix
                )[0, prefix:]
                target_expected = targets_for(
                    torch.tensor([start]), torch.tensor([target_context]), prefix + suffix
                )[0, prefix:]
                source_ok += int(torch.equal(source_prediction, source_expected))
                target_ok += int(torch.equal(target_prediction, target_expected))
                wrong_start_ok += int(torch.equal(wrong_prediction, source_expected))
                redirect += int(not torch.equal(source_prediction, target_expected))
                if delivery == "per_step":
                    reinjected = continue_from_state(
                        model, x_now, source_state, suffix,
                        context=torch.tensor([source_context], dtype=torch.long),
                    )[0].argmax(-1)
                    reinjected_ok += int(torch.equal(reinjected, source_expected))
                total += 1

    return {
        "delivery": delivery,
        "prefix_depth": prefix,
        "suffix_depth": suffix,
        "ordered_context_pairs": total,
        "state_transplant_exact_on_source_future": source_ok / total,
        "target_state_continuation_exact": target_ok / total,
        "wrong_start_state_exact_on_source_future": wrong_start_ok / total,
        "transplant_redirects_away_from_target": redirect / total,
        "source_context_reinjected_exact": reinjected_ok / total if delivery == "per_step" else None,
        "evidence": "LOCAL_LINUX_SYNTHETIC_RESEARCH_PROBE",
    }


def state_swap_experiment(seed: int = 20261202, steps: int = 400):
    return {
        "schema": "m1.state-swap-experiment/1",
        "seed": seed,
        "pairs_per_delivery": 108,
        "conditions": {
            delivery: state_swap_condition(delivery, seed=seed, steps=steps)
            for delivery in ("initial", "per_step")
        },
        "interpretation": "synthetic hidden-state intervention only; no M1 architecture selection",
    }


def save_checkpoint(model: ContextProbe, path: str | Path, delivery: str, horizon: str):
    torch.save({
        "schema": "m1.context-probe/1",
        "delivery": delivery,
        "horizon": horizon,
        "hidden": model.hidden,
        "state": model.state_dict(),
    }, Path(path))


def load_checkpoint(path: str | Path):
    payload = torch.load(Path(path), map_location="cpu", weights_only=True)
    if payload.get("schema") != "m1.context-probe/1":
        raise ValueError("bad checkpoint schema")
    model = ContextProbe(int(payload["hidden"]))
    model.load_state_dict(payload["state"], strict=True)
    model.eval()
    return model, {
        "delivery": payload["delivery"],
        "horizon": payload["horizon"],
        "hidden": payload["hidden"],
    }


def run_experiment(path: str | Path | None = None, steps: int = 400):
    arms = {}
    for delivery in ("initial", "per_step"):
        for horizon in ("fixed", "jitter"):
            _, arms[f"{delivery}_{horizon}"] = train_condition(delivery, horizon, steps=steps)
    result = {
        "schema": "m1.context-delivery-experiment/1",
        "seed": 20261202,
        "task": "two permutation families; same shared GRUCell; no halting",
        "conditions": arms,
        "state_swap": state_swap_experiment(steps=steps),
        "interpretation": "synthetic mechanism evidence only; no architecture selection",
    }
    if path:
        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=400)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run_experiment(args.output, args.steps)
    for name, row in result["conditions"].items():
        acc = row["accuracy_by_depth"]
        print(
            f"{name}: d8={acc[7]:.4f} d12={acc[11]:.4f} "
            f"d16={acc[15]:.4f} delta={row['parameter_delta_l2']:.6f}"
        )
