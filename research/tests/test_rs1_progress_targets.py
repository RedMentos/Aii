import pytest

from rs1_progress_targets import progress_targets


def test_targets_align_to_each_loop_and_preserve_event_gaps():
    # 0 -> 1 -> 2 -> 3 -> 0
    transition = (1, 2, 3, 0)
    assert progress_targets(transition, 0, (True, True, False, True)) == (1, 2, 2, 3)


def test_no_event_keeps_state_and_empty_sequence_is_empty():
    assert progress_targets((1, 2, 0), 2, (False, False)) == (2, 2)
    assert progress_targets((1, 2, 0), 1, ()) == ()


@pytest.mark.parametrize("transition,start,events", [
    ((0, 1), 0, (True,)),       # too few states
    ((1, 1, 2), 0, (True,)),    # not a permutation
    ((1, 2, 0), -1, (True,)),   # invalid start
    ((1, 2, 0), 0, (1,)),       # non-boolean event
])
def test_invalid_target_inputs_fail_closed(transition, start, events):
    with pytest.raises(ValueError):
        progress_targets(transition, start, events)
