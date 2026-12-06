"""Multi-seed horizon extrapolation for the M1 event-state recurrence probe.

Synthetic LOCAL_LINUX research only. This tests whether a trained recurrent
trajectory remains useful well beyond its training unroll; it does not certify
runtime utility, biological fidelity, or an architecture choice.
"""
import torch

from m1.research.state_transplant_probe import EventStateRNN, sample


def _train(seed: int, steps: int = 500, depth: int = 16):
    torch.manual_seed(seed)
    generator = torch.Generator().manual_seed(seed + 100)
    model = EventStateRNN()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003, weight_decay=0.0)
    previous_threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        for _ in range(steps):
            start, events, targets = sample(128, depth, 13, generator)
            logits = model.run(start, events)
            loss = torch.nn.functional.cross_entropy(
                logits.reshape(-1, 13), targets.reshape(-1)
            )
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
        return model
    finally:
        torch.set_num_threads(previous_threads)


def _evaluate_horizons(model, seed: int):
    scores = {}
    model.eval()
    with torch.no_grad():
        for horizon in (16, 32, 64, 128, 256, 512):
            start, events, targets = sample(
                512, horizon, 13,
                torch.Generator().manual_seed(seed + 1000 + horizon),
            )
            logits = model.run(start, events)
            scores[horizon] = (
                logits.argmax(-1) == targets
            ).float().mean().item()
    return scores


def test_training_horizon_extrapolation_is_measured_across_seeds():
    # Fixed training unroll = 16; evaluation extends to 32x that depth.
    # Thresholds are deliberately reported as a research gate, not a product SLA.
    all_scores = {}
    for seed in (23, 37, 53):
        model = _train(seed)
        scores = _evaluate_horizons(model, seed)
        all_scores[seed] = scores
        assert scores[16] >= 0.99
        assert scores[128] >= 0.95
        assert scores[512] >= 0.90

    # A seed-wise gate prevents one unusually good run hiding a failed seed.
    assert len(all_scores) == 3
