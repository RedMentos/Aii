import copy
import pytest

from rs1_rule_transfer import (
    build_episode, make_rules, manifest, split_rules, validate_source_disjoint
)


def test_rule_splits_are_deterministic_and_source_disjoint():
    rules = make_rules(states=7, count=30, seed=91)
    a = split_rules(rules)
    b = split_rules(make_rules(states=7, count=30, seed=91))
    validate_source_disjoint(a)
    assert manifest(a) == manifest(b)
    hashes = [r.source_sha256 for group in a.values() for r in group]
    assert len(hashes) == len(set(hashes))
    assert all(a[name] for name in ("train", "validation", "test"))


def test_leakage_negative_control_rejects_same_rule_in_two_splits():
    splits = split_rules(make_rules(count=12, seed=3))
    corrupted = copy.deepcopy(splits)
    corrupted["test"].append(corrupted["train"][0])
    with pytest.raises(ValueError, match="source hash leakage"):
        validate_source_disjoint(corrupted)


def test_episode_is_reproducible_and_has_bounded_observations():
    rule = make_rules(states=9, count=3, seed=4)[0]
    a = build_episode(rule, seed=101, horizon=32, support_size=9,
                      burst_probability=.4, observation_noise=.1)
    b = build_episode(rule, seed=101, horizon=32, support_size=9,
                      burst_probability=.4, observation_noise=.1)
    assert a == b
    assert a.horizon == len(a.events) == len(a.observations)
    assert len(a.support) == 9
    assert all(0 <= s < 9 and 0 <= t < 9 for s, t in a.support)
    assert all(0 <= obs < 9 for obs in a.observations)


def test_invalid_split_or_episode_settings_fail_closed():
    rules = make_rules(count=8)
    with pytest.raises(ValueError):
        split_rules(rules, train=.8, validation=.2)
    with pytest.raises(ValueError):
        build_episode(rules[0], seed=1, horizon=0)
