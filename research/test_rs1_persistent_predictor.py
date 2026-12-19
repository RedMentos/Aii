import torch
import pytest

from rs1_persistent_predictor import PersistentTransitionLearner


def make_data(seed=1):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(6, 5, 3, generator=g)
    y = torch.stack((x[..., 0] + 0.5 * x[..., 1], x[..., 2] - x[..., 1]), dim=-1)
    return x, y


def make_learner(seed=7):
    return PersistentTransitionLearner(
        3, 12, 2, learning_rate=0.01,
        replay_capacity=4, replay_batch_size=2, seed=seed,
    )


def params(learner):
    return [p.detach().clone() for p in learner.model.parameters()]


def test_observe_changes_weights_and_tracks_replay():
    learner = make_learner()
    before = params(learner)
    x, y = make_data()
    loss = learner.observe(x, y)
    assert torch.isfinite(torch.tensor(loss))
    assert learner.update_count == 1
    assert len(learner.replay) == 1
    assert any(not torch.equal(a, b) for a, b in zip(before, learner.model.parameters()))


def test_checkpoint_round_trip_preserves_prediction_optimizer_and_replay(tmp_path):
    learner = make_learner()
    for seed in (2, 3, 4):
        x, y = make_data(seed)
        learner.observe(x, y)
    x, _ = make_data(19)
    expected = learner.predict(x)
    path = tmp_path / "state.pt"
    learner.save(path)

    restored = make_learner(seed=99)
    restored.load(path)
    actual = restored.predict(x)
    assert torch.allclose(actual, expected, atol=1e-7, rtol=1e-6)
    assert restored.update_count == learner.update_count
    assert len(restored.replay) == len(learner.replay)
    assert len(restored.optimizer.state) == len(learner.optimizer.state)


def test_reset_control_has_no_learning_update():
    learner = make_learner()
    before = params(learner)
    assert learner.update_count == 0
    assert all(torch.equal(a, b) for a, b in zip(before, learner.model.parameters()))


def test_corrupt_checkpoint_is_rejected_without_mutating_live_model(tmp_path):
    learner = make_learner()
    before = params(learner)
    broken = tmp_path / "broken.pt"
    broken.write_bytes(b"not a torch checkpoint")
    with pytest.raises(Exception):
        learner.load(broken)
    assert learner.update_count == 0
    assert all(torch.equal(a, b) for a, b in zip(before, learner.model.parameters()))


def test_replay_capacity_is_bounded():
    learner = make_learner()
    for seed in range(10):
        x, y = make_data(seed)
        learner.observe(x, y)
    assert len(learner.replay) == learner.replay_capacity


def test_semantically_invalid_checkpoint_does_not_mutate_live_model(tmp_path):
    source = make_learner()
    x, y = make_data()
    source.observe(x, y)
    path = tmp_path / "invalid.pt"
    source.save(path)
    payload = torch.load(path, map_location="cpu", weights_only=True)
    payload["replay"] = [("not", "tensors")]
    torch.save(payload, path)

    target = make_learner(seed=31)
    before = params(target)
    with pytest.raises(ValueError, match="invalid replay"):
        target.load(path)
    assert target.update_count == 0
    assert all(torch.equal(a, b) for a, b in zip(before, target.model.parameters()))


def test_observe_rejects_feature_mismatch_before_replay_mutation():
    learner = make_learner()
    x, y = make_data()
    with pytest.raises(ValueError, match="input feature"):
        learner.observe(torch.randn(6, 5, 4), y)
    with pytest.raises(ValueError, match="target feature"):
        learner.observe(x, torch.randn(6, 5, 1))
    assert learner.replay == []
    assert learner.update_count == 0


@pytest.mark.parametrize("kind", ["input_width", "target_width", "nan_input", "nan_target"])
def test_load_rejects_invalid_replay_contract_transactionally(tmp_path, kind):
    source = make_learner()
    x, y = make_data()
    source.observe(x, y)
    path = tmp_path / "bad-replay.pt"
    source.save(path)
    payload = torch.load(path, map_location="cpu", weights_only=True)
    bad_x, bad_y = payload["replay"][0]
    if kind == "input_width":
        bad_x = torch.randn(bad_x.shape[0], bad_x.shape[1], 4)
    elif kind == "target_width":
        bad_y = torch.randn(bad_y.shape[0], bad_y.shape[1], 1)
    elif kind == "nan_input":
        bad_x = bad_x.clone()
        bad_x[0, 0, 0] = float("nan")
    else:
        bad_y = bad_y.clone()
        bad_y[0, 0, 0] = float("inf")
    payload["replay"] = [(bad_x, bad_y)]
    torch.save(payload, path)

    target = make_learner(seed=31)
    before = params(target)
    with pytest.raises(ValueError):
        target.load(path)
    assert target.update_count == 0
    assert target.replay == []
    assert all(torch.equal(a, b) for a, b in zip(before, target.model.parameters()))
