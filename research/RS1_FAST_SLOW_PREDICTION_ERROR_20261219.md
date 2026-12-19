# RS1 research note: separate transient and recurring prediction error — 2026-12-19

Status: [RESEARCH] design implication; [NICHT IMPLEMENTIERT] in RS1 code.

## New primary-source result

Shuaicheng Niu et al., *What Test-Time Training Corrects in Latent World Models? A Slow-Fast Approach*, arXiv:2611.29453v1, submitted 2026-11-22 (preprint; not treated as peer-reviewed).

Primary source: https://arxiv.org/abs/2611.29453

The paper decomposes prediction error on PushObj into an offset shared across candidate actions, which can shift the planner's effective goal, and an action-dependent component. Their analysis reports that the common offset alone recovers 91% of AdaJEPA's planning gain. Crucially, some offset is episode-specific: carrying that correction into later episodes may not help and can hurt. Recurring offsets and action-dependent error, by contrast, can benefit from retention. Their sft-JEPA therefore combines an episode-reset fast learner with a slower persistent LoRA learner. They report up to +22 planning-success points over AdaJEPA across PushObj, PointMaze, RoboCasa and OGBench.

## Implication for RS1

This is a direct warning against treating all predictor updates as equally persistent. RS1 should preserve one integrated knowledge system, but separate timescales and attribution of plasticity:

1. A fast, disposable state/update handles episode-local nuisance offsets and recent context.
2. A slow persistent parameter path accumulates only recurring, cross-episode predictive structure after validation.
3. Action-conditioned prediction error must be measured separately from action-independent/common-mode error.
4. A candidate persistent update must be tested against prior regimes; if it only fits one episode or harms prior regimes, do not consolidate it.

This does not require two conversational models or two independent knowledge stores. A fast state vector and a small slow residual/LoRA path within one shared predictor are sufficient experimental candidates.

## Concrete amendment to the next RS1 experiment

Extend the matched persistent-predictor ablation with two error channels and two update timescales:
- fast_episode_state: reset at each episode boundary, never checkpointed as learned knowledge;
- slow_persistent_delta: updated only from recurring/action-dependent residual after multi-episode evidence.

Use identical initial weights and seeded streams across frozen predictor, persistent single-rate update, fast-only reset update, fast + slow persistent update, and fast + slow with shuffled action/target pairing (negative control).

For every episode, measure held-out prediction error decomposed into common-mode and action-dependent components, transfer/forgetting on previous regimes, parameter delta per path, gradient norms, checkpoint bytes and restart equivalence. Do not accept the two-timescale hypothesis unless it beats the single-rate baseline without increased cross-regime forgetting.

## Boundaries

The result is from controlled robotics/world-model tasks with action/state transitions. It does not establish open-domain language learning, phone feasibility or a universal need for LoRA. The paper is a preprint. No source code or model weights were reused in this note; no third-party dependency was added. This is a research-driven experiment proposal, not a product implementation or runtime claim.