import io

import torch

from rs1_recurrent_rule_learner import evaluate, sample_batch, train


def test_source_disjoint_rule_induction_learns_and_retains_support_context():
    previous_threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        for seed in (11, 23, 37):
            model, final_loss, parameter_delta = train(seed)
            scores = evaluate(model, seed + 100)
            assert parameter_delta > 0.1
            assert final_loss < 0.25
            assert scores[1] >= 0.95
            assert scores[8] >= 0.98
            assert scores[64] >= 0.90

            # Resetting recurrent state at each query step destroys support memory.
            support, query, target = sample_batch(256, 4, 16, seed + 9000)
            with torch.no_grad():
                recurrent = model(support, query).argmax(-1)
                reset = model(support, query, reset_query=True).argmax(-1)
            assert (recurrent == target).float().mean().item() > 0.85
            assert (reset == target).float().mean().item() < 0.45

            # Updated parameters persist through an exact state-dict roundtrip.
            buffer = io.BytesIO()
            torch.save(model.state_dict(), buffer)
            buffer.seek(0)
            restored = type(model)(states=4)
            restored.load_state_dict(torch.load(buffer, weights_only=True))
            restored.eval()
            with torch.no_grad():
                before = model(support, query)
                after = restored(support, query)
            assert torch.equal(before, after)
    finally:
        torch.set_num_threads(previous_threads)
