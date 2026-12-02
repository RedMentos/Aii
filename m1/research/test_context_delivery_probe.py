import torch
from torch.nn import functional as F
from m1.research.context_delivery_probe import (
    TABLE, ContextProbe, targets_for, train_condition, save_checkpoint, load_checkpoint
)


def test_two_context_families_are_distinct_permutations():
    for row in TABLE:
        assert sorted(row) == list(range(9))
    assert TABLE[0] != TABLE[2] and TABLE[1] != TABLE[3]
    starts = torch.arange(9).repeat_interleave(4)
    contexts = torch.arange(4).repeat(9)
    assert targets_for(starts, contexts, 1).shape == (36, 1)


def test_initial_and_per_step_context_change_internal_trajectories():
    model = ContextProbe(24).eval()
    x = F.one_hot(torch.tensor([3, 3, 3, 3]), 9).float()
    contexts = torch.tensor([0, 1, 2, 3])
    with torch.no_grad():
        _, initial = model(x, contexts, 12, delivery="initial", trace=True)
        _, per_step = model(x, contexts, 12, delivery="per_step", trace=True)
        _, ablated = model(x, torch.zeros_like(contexts), 12, delivery="initial", trace=True)
    assert initial.shape == per_step.shape == (4, 12, 24)
    assert not torch.equal(initial[0], initial[1])
    assert not torch.equal(per_step[0], per_step[2])
    assert torch.equal(ablated[0], ablated[1])
    assert torch.equal(ablated[0], ablated[2])
    assert torch.equal(ablated[0], ablated[3])


def test_real_updates_context_ablation_and_variable_depth():
    _, report = train_condition("per_step", "fixed", steps=400)
    assert report["parameter_delta_l2"] > 0
    assert report["parameter_tensors_changed"] > 0
    assert report["nonzero_gradient_steps"] == 400
    assert min(report["accuracy_by_depth"][:8]) >= .99
    assert report["context_ablation_equal"]
    assert min(report["context_state_l2"]["ring_direction"]) > 0
    assert min(report["context_state_l2"]["permuted_direction"]) > 0
    assert len(report["accuracy_by_depth"]) == 16

    _, jitter = train_condition("initial", "jitter", steps=80, seed=19)
    assert set(jitter["depth_histogram"]).issubset({"4", "5", "6", "7", "8"})
    assert len(jitter["depth_histogram"]) >= 2
    assert sum(jitter["depth_histogram"].values()) == 80


def test_checkpoint_reload_is_exact_and_inference_is_read_only(tmp_path):
    model, _ = train_condition("initial", "fixed", seed=11, steps=250)
    x = F.one_hot(torch.tensor([0, 0, 4, 4]), 9).float()
    contexts = torch.tensor([0, 1, 2, 3])
    before = {key: value.detach().clone() for key, value in model.state_dict().items()}
    with torch.no_grad():
        expected = model(x, contexts, 12, delivery="initial")
    path = tmp_path / "probe.pt"
    save_checkpoint(model, path, "initial", "fixed")
    restored, metadata = load_checkpoint(path)
    with torch.no_grad():
        actual = restored(x, contexts, 12, delivery="initial")
    assert metadata == {"delivery": "initial", "horizon": "fixed", "hidden": 48}
    assert torch.equal(expected, actual)
    assert all(torch.equal(before[key], value) for key, value in model.state_dict().items())


def test_no_architecture_depth_cap():
    model = ContextProbe(16).eval()
    x = F.one_hot(torch.tensor([0, 1]), 9).float()
    contexts = torch.tensor([0, 2])
    with torch.no_grad():
        logits, states = model(x, contexts, 17, delivery="initial", trace=True)
    assert logits.shape == (2, 17, 9)
    assert states.shape == (2, 17, 16)
    assert torch.isfinite(logits).all()
    assert torch.isfinite(states).all()


def test_state_swap_separates_internal_context_from_repeated_external_cue():
    from m1.research.context_delivery_probe import state_swap_experiment
    result = state_swap_experiment(seed=20261202, steps=400)
    initial = result["conditions"]["initial"]
    per_step = result["conditions"]["per_step"]
    assert initial["ordered_context_pairs"] == 108
    assert initial["state_transplant_exact_on_source_future"] == 1.0
    assert initial["target_state_continuation_exact"] == 1.0
    assert initial["wrong_start_state_exact_on_source_future"] == 0.0
    assert per_step["state_transplant_exact_on_source_future"] < 0.1
    assert per_step["target_state_continuation_exact"] < 0.1
    assert per_step["source_context_reinjected_exact"] == 1.0
    assert per_step["wrong_start_state_exact_on_source_future"] == 0.0
