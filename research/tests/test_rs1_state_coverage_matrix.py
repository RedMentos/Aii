import torch
from rs1_state_coverage_matrix import sample_batch, SupportConditionedGRU


def test_sampler_is_seed_deterministic_and_targets_follow_rule():
    a = sample_batch(32, 8, 40, 123)
    b = sample_batch(32, 8, 40, 123)
    assert all(torch.equal(x, y) for x, y in zip(a, b))
    support, query, target = a
    assert support.shape == (32, 8, 18)
    assert query.shape == (32, 40, 18)
    assert target.shape == (32, 40)
    for episode in support:
        src = episode[:, :8].argmax(-1)
        dst = episode[:, 8:16].argmax(-1)
        assert sorted(src.tolist()) == list(range(8))
        assert sorted(dst.tolist()) == list(range(8))
    for i in range(32):
        mapping = {}
        for row in support[i]:
            mapping[int(row[:8].argmax())] = int(row[8:16].argmax())
        state = int(query[i, 0, :8].argmax())
        for t in range(40):
            if t:
                state = int(query[i, t, :8].argmax())
            if query[i, t, 17].item():
                state = mapping[state]
            assert state == int(target[i, t])


def test_recurrent_probe_emits_finite_logits_for_eight_state_case():
    support, query, _ = sample_batch(4, 8, 12, 9)
    model = SupportConditionedGRU(8, hidden=32)
    logits = model(support, query)
    assert logits.shape == (4, 12, 8)
    assert torch.isfinite(logits).all()
