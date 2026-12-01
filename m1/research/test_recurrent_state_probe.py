from __future__ import annotations

import torch
from torch.nn import functional as F

from m1.research.recurrent_state_probe import (
    SharedStateRecurrentProbe,
    load_checkpoint,
    save_checkpoint,
    train_probe,
)


def test_same_shared_weights_produce_context_conditioned_trajectories() -> None:
    model, report = train_probe(seed=20261201, steps=200, train_depth=8)
    assert report["parameter_delta_l2"] > 0.0
    assert report["parameter_tensors_changed"] > 0
    assert min(report["accuracy_by_step"]) >= 0.99
    assert max(report["accuracy_before_training_by_step"]) < 0.99
    assert report["final_eval_loss"] < report["initial_eval_loss"]
    assert report["counterfactual_prediction_disagreement_by_step"] == [1.0] * 8
    assert report["extrapolation_accuracy_by_step"][:8] == [1.0] * 8
    assert min(report["hidden_state_l2_distance_by_step"]) > 0.0
    assert report["extrapolation_finite"] is True

    starts = F.one_hot(torch.tensor([3, 3]), num_classes=9).to(torch.float32)
    contexts = torch.tensor([0, 1], dtype=torch.long)
    with torch.no_grad():
        logits = model(starts, contexts, depth=8)
    assert isinstance(logits, torch.Tensor)
    assert torch.equal(logits[0].argmax(dim=-1), torch.tensor([4, 5, 6, 7, 8, 0, 1, 2]))
    assert torch.equal(logits[1].argmax(dim=-1), torch.tensor([2, 1, 0, 8, 7, 6, 5, 4]))


def test_context_ablation_removes_counterfactual_difference() -> None:
    model = SharedStateRecurrentProbe(n_positions=8, hidden_dim=32).eval()
    starts = F.one_hot(torch.tensor([5, 5]), num_classes=8).to(torch.float32)
    contexts = torch.tensor([0, 1], dtype=torch.long)
    with torch.no_grad():
        _, normal_states = model(starts, contexts, depth=12, include_context=True, return_trace=True)
        _, ablated_states = model(starts, contexts, depth=12, include_context=False, return_trace=True)
    assert not torch.equal(normal_states[0], normal_states[1])
    assert torch.equal(ablated_states[0], ablated_states[1])


def test_trace_has_one_state_per_recurrent_application_without_a_depth_cap() -> None:
    model = SharedStateRecurrentProbe(n_positions=8, hidden_dim=16).eval()
    starts = F.one_hot(torch.tensor([0, 1]), num_classes=8).to(torch.float32)
    contexts = torch.tensor([0, 1], dtype=torch.long)
    before = {key: value.detach().clone() for key, value in model.state_dict().items()}
    with torch.no_grad():
        logits, states = model(starts, contexts, depth=17, return_trace=True)
    assert logits.shape == (2, 17, 8)
    assert states.shape == (2, 17, 16)
    assert torch.isfinite(logits).all()
    assert torch.isfinite(states).all()
    assert all(torch.equal(before[key], value) for key, value in model.state_dict().items())


def test_parameter_updates_survive_checkpoint_reload(tmp_path) -> None:
    model, report = train_probe(seed=7, steps=120, train_depth=8)
    assert report["parameter_delta_l2"] > 0.0
    starts = F.one_hot(torch.tensor([2, 2]), num_classes=9).to(torch.float32)
    contexts = torch.tensor([0, 1], dtype=torch.long)
    with torch.no_grad():
        expected = model(starts, contexts, depth=8)

    checkpoint = tmp_path / "probe.pt"
    save_checkpoint(model, checkpoint)
    restored = load_checkpoint(checkpoint)
    with torch.no_grad():
        actual = restored(starts, contexts, depth=8)

    assert isinstance(expected, torch.Tensor)
    assert isinstance(actual, torch.Tensor)
    assert torch.equal(expected, actual)
