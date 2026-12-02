"""Policies: hand-written baselines, the formula language the search works in, and the oracle."""
from __future__ import annotations

import math
import random

from sim import FEATURES

# ---------------------------------------------------------------- baselines (each returns a priority function)


def reactive():
    return lambda f: -1.0


def top_k(k):
    # Render whole replies for the k most likely acts, most likely first. pcov_rank is the rank of this piece's
    # coverage, so pieces of the top-k replies have rank < k (pieces shared by several top replies rank higher).
    return lambda f: (f["p"] + 1.0) if f["pcov_rank"] < k else -1.0


def value_per_cost(threshold):
    return lambda f: (f["p"] / f["cost"]) if f["p"] >= threshold else -1.0


def deadline_value(alpha, threshold):
    # Coverage, boosted for calls whose caller turn is expected to end sooner; per render second.
    return lambda f: (f["p"] * (1.0 + alpha / (f["rem"] + 0.25)) / f["cost"]) if f["p"] >= threshold else -1.0


def oracle():
    # Used with simulate(oracle=True): features show the truth; do the needed work, earliest deadline first.
    return lambda f: (1.0 / (f["rem"] + 0.05)) if f["p"] > 0.5 else -1.0


BASELINE_GRID = {
    "B1_topk": [("top_k", (k,)) for k in (1, 2, 3, 4, 6)],
    "B2_value_cost": [("value_per_cost", (t,)) for t in (0.0, 0.05, 0.1, 0.2, 0.3, 0.45)],
    "B3_deadline": [("deadline_value", (a, t)) for a in (0.0, 0.5, 1.0, 2.0, 4.0) for t in (0.0, 0.05, 0.1, 0.2, 0.3)],
}
MAKERS = {"top_k": top_k, "value_per_cost": value_per_cost, "deadline_value": deadline_value}

# ---------------------------------------------------------------- formula language for the search
# A formula is a small expression tree over the same features the baselines use. Score > 0 means "worth starting".

OPS = {"+": 2, "-": 2, "*": 2, "/": 2, "min": 2, "max": 2, "neg": 1, "sqrt": 1}


def random_tree(rng: random.Random, depth=3):
    if depth <= 0 or rng.random() < 0.3:
        if rng.random() < 0.7:
            return ("f", rng.choice(FEATURES))
        return ("c", round(rng.uniform(-1, 2), 3))
    op = rng.choice(list(OPS))
    if OPS[op] == 1:
        return (op, random_tree(rng, depth - 1))
    return (op, random_tree(rng, depth - 1), random_tree(rng, depth - 1))


def to_src(t):
    k = t[0]
    if k == "f":
        return f'f["{t[1]}"]'
    if k == "c":
        return repr(t[1])
    if k == "neg":
        return f"(-{to_src(t[1])})"
    if k == "sqrt":
        return f"math.sqrt(abs({to_src(t[1])}))"
    a, b = to_src(t[1]), to_src(t[2])
    if k == "/":
        return f"({a}/({b} if abs({b})>1e-6 else 1e-6))"
    if k in ("min", "max"):
        return f"{k}({a},{b})"
    return f"({a}{k}{b})"


def compile_tree(t):
    src = to_src(t)
    fn = eval(f"lambda f: {src}", {"math": math, "min": min, "max": max})  # our own generated source, no outside input
    def safe(f):
        try:
            v = fn(f)
            return v if v == v and abs(v) < 1e12 else -1.0
        except (OverflowError, ZeroDivisionError, ValueError):
            return -1.0
    return safe


def size(t):
    return 1 + sum(size(x) for x in t[1:] if isinstance(x, tuple))


def _nodes(t, path=()):
    yield path, t
    for i, x in enumerate(t[1:], start=1):
        if isinstance(x, tuple):
            yield from _nodes(x, path + (i,))


def _replace(t, path, new):
    if not path:
        return new
    lst = list(t)
    lst[path[0]] = _replace(t[path[0]], path[1:], new)
    return tuple(lst)


def mutate(rng, t):
    nodes = list(_nodes(t))
    path, node = rng.choice(nodes)
    r = rng.random()
    if node[0] == "c" and r < 0.5:
        return _replace(t, path, ("c", round(node[1] * math.exp(rng.gauss(0, 0.4)) + rng.gauss(0, 0.05), 3)))
    if node[0] == "f" and r < 0.5:
        return _replace(t, path, ("f", rng.choice(FEATURES)))
    return _replace(t, path, random_tree(rng, 2))


def crossover(rng, a, b):
    pa, _ = rng.choice(list(_nodes(a)))
    _, nb = rng.choice(list(_nodes(b)))
    return _replace(a, pa, nb)


# Seed formulas proposed by Claude (labeled: AI-proposed starting points, not results):
#  1. deadline value per cost (the strongest hand-written idea, as a formula)
#  2. "hedge early, commit late": early in a turn favor pieces shared by many possible replies; later favor the
#     single most likely reply.
#  3. waste-aware: only start a piece if it's likely to be needed and can finish before the turn is expected to end.
CLAUDE_SEEDS = [
    ("/", ("*", ("f", "p"), ("+", ("c", 1.0), ("/", ("c", 1.0), ("+", ("f", "rem"), ("c", 0.25))))), ("f", "cost")),
    ("-", ("+", ("*", ("f", "share"), ("f", "ent")), ("*", ("f", "p"), ("f", "pmax"))), ("c", 0.15)),
    ("-", ("*", ("f", "p"), ("min", ("c", 1.0), ("/", ("f", "rem"), ("f", "cost")))), ("c", 0.12)),
]
