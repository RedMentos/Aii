"""Deterministic source-disjoint finite-state rule benchmark substrate (RS1-0).

Creates auditable episodes only. It does not train a model or imply that
recurrence has generalized. Rules are exposed through support examples;
the query trajectory is held out.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import random
from typing import Iterable


@dataclass(frozen=True)
class Rule:
    rule_id: str
    transition: tuple[int, ...]
    source_sha256: str


@dataclass(frozen=True)
class Episode:
    rule_id: str
    source_sha256: str
    support: tuple[tuple[int, int], ...]
    start_state: int
    horizon: int
    events: tuple[bool, ...]
    observations: tuple[int, ...]
    target_state: int


def _canonical_rule(states: int, transition: tuple[int, ...]) -> bytes:
    return json.dumps({"states": states, "transition": transition},
                      sort_keys=True, separators=(",", ":")).encode()


def make_rules(*, states: int = 8, count: int = 30, seed: int = 17) -> list[Rule]:
    if states < 3 or count < 3:
        raise ValueError("states and count must both be >= 3")
    rng = random.Random(seed)
    rules: list[Rule] = []
    seen: set[tuple[int, ...]] = set()
    while len(rules) < count:
        table = list(range(states))
        rng.shuffle(table)
        transition = tuple(table)
        if transition in seen:
            continue
        seen.add(transition)
        sha = hashlib.sha256(_canonical_rule(states, transition)).hexdigest()
        rules.append(Rule(f"rule-{sha[:12]}", transition, sha))
    return rules


def split_rules(rules: Iterable[Rule], *, train: float = .6, validation: float = .2):
    rules = list(rules)
    if not 0 < train < 1 or not 0 < validation < 1 or train + validation >= 1:
        raise ValueError("train and validation fractions must be positive and sum below 1")
    if len({r.source_sha256 for r in rules}) != len(rules):
        raise ValueError("duplicate rule source hash")
    ordered = sorted(rules, key=lambda r: r.source_sha256)
    n_train = max(1, int(len(ordered) * train))
    n_val = max(1, int(len(ordered) * validation))
    if n_train + n_val >= len(ordered):
        raise ValueError("not enough rules for three non-empty splits")
    return {"train": ordered[:n_train],
            "validation": ordered[n_train:n_train+n_val],
            "test": ordered[n_train+n_val:]}


def build_episode(rule: Rule, *, seed: int, horizon: int = 8,
                  support_size: int = 4, burst_probability: float = .25,
                  observation_noise: float = 0.0) -> Episode:
    if horizon < 1 or support_size < 1:
        raise ValueError("horizon and support_size must be positive")
    if not 0 <= burst_probability <= 1 or not 0 <= observation_noise <= 1:
        raise ValueError("probabilities must be in [0, 1]")
    rng = random.Random(seed)
    states = len(rule.transition)
    support_states = rng.sample(range(states), min(support_size, states))
    support = tuple((s, rule.transition[s]) for s in support_states)
    start = rng.randrange(states)
    state = start
    events = tuple(rng.random() >= burst_probability for _ in range(horizon))
    observations = []
    for active in events:
        if active:
            state = rule.transition[state]
        observed = state
        if rng.random() < observation_noise:
            observed = rng.randrange(states)
        observations.append(observed)
    return Episode(rule.rule_id, rule.source_sha256, support, start, horizon,
                   events, tuple(observations), state)


def validate_source_disjoint(splits: dict[str, list[Rule]]) -> None:
    required = {"train", "validation", "test"}
    if set(splits) != required:
        raise ValueError(f"splits must be exactly {sorted(required)}")
    owners: dict[str, str] = {}
    ids: dict[str, str] = {}
    for split, rules in splits.items():
        for rule in rules:
            previous = owners.setdefault(rule.source_sha256, split)
            if previous != split:
                raise ValueError(f"source hash leakage: {previous} -> {split}")
            previous_id = ids.setdefault(rule.rule_id, split)
            if previous_id != split:
                raise ValueError(f"rule id leakage: {previous_id} -> {split}")
    if any(not splits[name] for name in required):
        raise ValueError("each split must contain at least one rule")


def manifest(splits: dict[str, list[Rule]]) -> dict:
    validate_source_disjoint(splits)
    return {name: [{"rule_id": r.rule_id, "source_sha256": r.source_sha256,
                    "transition": list(r.transition)} for r in rules]
            for name, rules in sorted(splits.items())}
