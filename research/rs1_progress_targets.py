"""Ground-truth intermediate targets for RS1 recurrent state-tracking probes.

This is benchmark data plumbing, not a learner or evidence of recurrence.
"""
from __future__ import annotations

from collections.abc import Sequence


def progress_targets(transition: Sequence[int], start_state: int,
                     events: Sequence[bool]) -> tuple[int, ...]:
    """Return state after each event slot; False means an explicit no-op gap.

    The output has exactly len(events) entries and excludes the initial state.
    This creates depth-aligned supervision targets for controlled experiments
    without deriving targets from noisy observations.
    """
    if len(transition) < 3:
        raise ValueError("transition table must contain at least 3 states")
    if sorted(transition) != list(range(len(transition))):
        raise ValueError("transition table must be a permutation of state ids")
    if not isinstance(start_state, int) or not 0 <= start_state < len(transition):
        raise ValueError("start_state is outside the transition table")
    state = start_state
    targets: list[int] = []
    for active in events:
        if not isinstance(active, bool):
            raise ValueError("event flags must be booleans")
        if active:
            state = transition[state]
        targets.append(state)
    return tuple(targets)
