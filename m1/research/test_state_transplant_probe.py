import torch
from m1.research.state_transplant_probe import EventStateRNN, sample, train, transplant_metrics


def test_event_stream_encodes_only_context_changes():
    g = torch.Generator().manual_seed(4)
    start, events, targets = sample(32, 40, 13, g, 0.25)
    assert start.shape == (32,) and events.shape == targets.shape == (32, 40)
    assert torch.all(events[:, 0] > 0)
    assert set(torch.unique(events).tolist()) <= {0, 1, 2}


def test_shared_state_is_observable_beyond_500_steps_without_weight_mutation():
    model = EventStateRNN().eval()
    start = torch.tensor([2, 2])
    events = torch.zeros(2, 513, dtype=torch.long)
    events[0, 0], events[1, 0] = 1, 2
    before = {k: v.detach().clone() for k, v in model.state_dict().items()}
    with torch.no_grad():
        logits, states = model.run(start, events, return_states=True)
    assert logits.shape == (2, 513, 13) and states.shape == (2, 513, 48)
    assert torch.isfinite(states).all() and not torch.equal(states[0], states[1])
    assert all(torch.equal(before[k], v) for k, v in model.state_dict().items())


def test_numeric_update_and_state_reuse_beat_reset_control():
    model, report = train(seed=23, steps=500, depth=16)
    metrics = transplant_metrics(model)
    assert report["parameter_delta_l2"] > 0
    assert report["final_loss"] < 0.05
    assert metrics["source_a_continuation_accuracy"] >= 0.99
    assert metrics["source_b_continuation_accuracy"] >= 0.99
    assert metrics["reset_state_accuracy_on_a"] < 0.2
    assert metrics["prefix_hidden_l2_gap"] > 0
