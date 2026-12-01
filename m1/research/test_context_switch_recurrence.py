from __future__ import annotations

import torch

from m1.research.context_switch_recurrence import (
    ContextSwitchRNN,
    load_checkpoint,
    sample_context_batch,
    save_checkpoint,
    train_model,
)


def test_shared_cell_keeps_running_without_an_architecture_depth_cap() -> None:
    model = ContextSwitchRNN(n_positions=13, hidden_dim=32, mode="event").eval()
    starts = torch.tensor([4, 4], dtype=torch.long)
    tokens = torch.zeros((2, 257), dtype=torch.long)
    tokens[0, 0] = 1
    tokens[1, 0] = 2
    before = {key: value.detach().clone() for key, value in model.state_dict().items()}
    with torch.no_grad():
        logits, states = model(starts, tokens, return_trace=True)
    assert logits.shape == (2, 257, 13)
    assert states.shape == (2, 257, 32)
    assert torch.isfinite(logits).all()
    assert torch.isfinite(states).all()
    assert not torch.equal(states[0], states[1])
    assert all(torch.equal(before[key], value) for key, value in model.state_dict().items())


def test_event_learning_generalizes_and_fails_negative_context_controls(tmp_path) -> None:
    model, report = train_model(seed=3, mode="event", supervision="dense", steps=600)
    assert report["parameter_delta_l2"] > 0.0
    assert report["parameter_tensors_changed"] > 0
    assert report["mean_preclip_gradient_l2"] > 0.0
    assert report["no_update_accuracy_on_train_distribution"] < 0.2
    assert report["metrics"]["switch_0.15_length_16"]["sequence_step_accuracy"] >= 0.99
    assert report["metrics"]["switch_0.15_length_64"]["sequence_step_accuracy"] >= 0.98
    assert report["metrics"]["switch_0.15_length_128"]["sequence_step_accuracy"] >= 0.98
    assert report["metrics"]["shuffled_context_order_accuracy"] < 0.15
    assert report["metrics"]["dropped_change_events_accuracy"] < 0.25

    starts = torch.tensor([2, 2], dtype=torch.long)
    tokens = torch.tensor([[1, 0, 2, 0, 0, 1], [2, 0, 1, 0, 0, 2]], dtype=torch.long)
    with torch.no_grad():
        expected = model(starts, tokens)
    path = tmp_path / "context_switch.pt"
    save_checkpoint(model, path)
    restored = load_checkpoint(path)
    with torch.no_grad():
        actual = restored(starts, tokens)
    assert torch.equal(expected, actual)


def test_event_generator_encodes_only_context_changes() -> None:
    generator = torch.Generator().manual_seed(44)
    _, tokens, _, directions = sample_context_batch(
        64, 80, 13, generator, mode="event", switch_probability=0.25
    )
    assert torch.all(tokens[:, 0] != 0)
    observed_changes = directions[:, 1:] != directions[:, :-1]
    encoded_changes = tokens[:, 1:] != 0
    assert torch.equal(observed_changes, encoded_changes)
    assert set(torch.unique(tokens).tolist()).issubset({0, 1, 2})
