"""Discrete-time simulator: speculative preparation of voice replies on a shared CPU pool.

Trusted harness. A policy only sees the features built here and returns a priority score per candidate job; it never
sees the true next act, the true turn end, or anything about other episodes. See preregistration.md.
"""
from __future__ import annotations

import functools
import math
import random
from dataclasses import dataclass, field

DT = 0.05  # seconds per tick

FAMILIES = {
    # name: generator parameters
    "A": dict(states=(6, 9), acts=8, cores=(2, 4), alpha=0.6, decoy=0.15, gamma=(0.8, 1.6), turn_med=2.6, turn_sig=0.55,
              core_cost=1.3, exit_cost=0.7, calls=2, workers=1, turns=(8, 12), quality=(0.55, 1.0)),
    "T1": dict(states=(6, 9), acts=8, cores=(2, 4), alpha=0.6, decoy=0.35, gamma=(0.8, 1.6), turn_med=2.6, turn_sig=0.55,
               core_cost=1.3, exit_cost=0.7, calls=2, workers=1, turns=(8, 12), quality=(0.55, 1.0)),
    "T2": dict(states=(6, 9), acts=8, cores=(2, 4), alpha=0.6, decoy=0.15, gamma=(0.8, 1.6), turn_med=3.6, turn_sig=0.6,
               core_cost=1.3, exit_cost=0.7, calls=3, workers=2, turns=(8, 12), quality=(0.55, 1.0)),
    "T3": dict(states=(9, 13), acts=10, cores=(3, 6), alpha=0.9, decoy=0.15, gamma=(0.6, 2.0), turn_med=2.2, turn_sig=0.5,
               core_cost=1.6, exit_cost=0.5, calls=2, workers=1, turns=(8, 12), quality=(0.5, 1.0)),
}


@dataclass
class Graph:
    n_states: int
    n_acts: int
    prior: list           # prior[s][a]: what the predictor believes before any evidence
    truth: list           # truth[s][a]: what callers actually do (slightly different: predictors are imperfect)
    core: list            # core[s][a] -> segment id or None (static reply, e.g. goodbye or transfer)
    exit: list            # exit[s][a] -> segment id or None
    nxt: list             # nxt[s][a] -> next state, -1 ends the call
    cost: dict            # segment id -> render seconds
    play: dict            # segment id -> playback seconds
    bridge_play: list     # per act: static bridge playback seconds


def _dirichlet(rng, n, alpha):
    xs = [rng.gammavariate(alpha, 1.0) for _ in range(n)]
    s = sum(xs)
    return [x / s for x in xs]


def make_graph(rng: random.Random, fam: dict) -> Graph:
    S = rng.randint(*fam["states"])
    A = fam["acts"]
    prior, truth, core, exit_, nxt = [], [], [], [], []
    cost, play = {}, {}
    end_acts = {A - 1}  # last act: "that's all, thanks" / transfer: static reply, ends the call
    for s in range(S):
        p = _dirichlet(rng, A, fam["alpha"])
        p[A - 1] *= 0.25 if s < S - 2 else 2.0
        z = sum(p); p = [x / z for x in p]
        prior.append(p)
        noisy = [max(1e-6, x * math.exp(rng.gauss(0, 0.35))) for x in p]
        z = sum(noisy); truth.append([x / z for x in noisy])
        n_cores = rng.randint(*fam["cores"])
        cores = [f"c{s}_{k}" for k in range(n_cores)]
        for c in cores:
            cost[c] = fam["core_cost"] * math.exp(rng.gauss(0, 0.35))
            play[c] = 2.2 * math.exp(rng.gauss(0, 0.3))
        crow, xrow, nrow = [], [], []
        for a in range(A):
            if a in end_acts:
                crow.append(None); xrow.append(None); nrow.append(-1); continue
            c = rng.choice(cores)
            t = min(S - 1, max(0, s + rng.choice([0, 1, 1, 2, -1])))
            x = f"x{s}_{t}"
            if x not in cost:
                cost[x] = fam["exit_cost"] * math.exp(rng.gauss(0, 0.35))
                play[x] = 1.1 * math.exp(rng.gauss(0, 0.3))
            crow.append(c); xrow.append(x); nrow.append(t)
        core.append(crow); exit_.append(xrow); nxt.append(nrow)
    bridge = [0.5 + 0.5 * rng.random() for _ in range(A)]
    return Graph(S, A, prior, truth, core, exit_, nxt, cost, play, bridge)


@functools.lru_cache(maxsize=None)
def _cond_remaining_table(med, sig):
    """E[L - t | L > t] for lognormal turn length, on a grid. The policy may know the turn-length distribution."""
    rng = random.Random(7)
    samples = sorted(med * math.exp(rng.gauss(0, sig)) for _ in range(20000))
    table = []
    import bisect
    for i in range(0, 400):
        t = i * DT
        j = bisect.bisect_right(samples, t)
        tail = samples[j:]
        table.append((sum(tail) / len(tail) - t) if tail else 0.2)
    return tuple(table)


@dataclass
class Turn:
    state: int
    act: int              # true act (hidden from policy)
    length: float         # true caller-turn length (hidden)
    decoy: int | None     # an act the early evidence points to (hidden)
    switch: float         # fraction of the turn after which evidence points to the truth
    quality: float
    gamma: float


@dataclass
class Episode:
    graph: Graph
    calls: list           # list of list[Turn]
    starts: list          # call start offsets (seconds)
    fam: dict


def make_episode(seed: int, family: str) -> Episode:
    fam = FAMILIES[family]
    rng = random.Random(seed * 7919 + sum(map(ord, family)) * 131)
    g = make_graph(rng, fam)
    calls = []
    for _ in range(fam["calls"]):
        s, turns = 0, []
        for _ in range(rng.randint(*fam["turns"])):
            a = rng.choices(range(g.n_acts), weights=g.truth[s])[0]
            L = fam["turn_med"] * math.exp(rng.gauss(0, fam["turn_sig"]))
            decoy = None
            if rng.random() < fam["decoy"]:
                others = [b for b in range(g.n_acts) if b != a]
                decoy = rng.choices(others, weights=[g.prior[s][b] for b in others])[0]
            turns.append(Turn(s, a, L, decoy, 0.4 + 0.4 * rng.random(), rng.uniform(*fam["quality"]), rng.uniform(*fam["gamma"])))
            s = g.nxt[s][a]
            if s < 0:
                break
        calls.append(turns)
    starts = [i * 1.7 + rng.random() for i in range(fam["calls"])]
    return Episode(g, calls, starts, fam)


def belief(g: Graph, turn: Turn, elapsed: float, fam: dict | None = None) -> list:
    """What the predictor shows the policy at `elapsed` seconds into the caller's turn: the prior, pulled toward
    the act the evidence currently points at. Early evidence can point at a decoy (a garden-path start)."""
    prior = g.prior[turn.state]
    if elapsed <= 0:
        return prior
    frac = min(1.0, elapsed / turn.length)
    w = turn.quality * frac ** turn.gamma
    target = turn.decoy if (turn.decoy is not None and frac < turn.switch) else turn.act
    if turn.decoy is not None and frac < turn.switch:
        w *= 0.8
    b = [(1 - w) * p for p in prior]
    b[target] += w
    return b


FEATURES = ("p", "cost", "share", "elapsed", "rem", "pmax", "ent", "is_core", "slack", "pcov_rank")


@dataclass
class Result:
    latencies: list = field(default_factory=list)    # useful latency per caller turn (s)
    dead_air: list = field(default_factory=list)
    wasted: float = 0.0
    rendered: float = 0.0
    zero_wait: int = 0


def simulate(ep: Episode, policy, oracle: bool = False) -> Result:
    """policy(features: dict) -> float priority; start the best job only if its score > 0."""
    g, fam = ep.graph, ep.fam
    rem_table = _cond_remaining_table(fam["turn_med"], fam["turn_sig"])
    W = fam["workers"]
    res = Result()
    n = len(ep.calls)
    # Per-call state machine: phase 'wait' (before start), 'caller' (caller talking), 'agent' (agent replying), 'done'
    ph = ["wait"] * n
    ti = [0] * n                 # current turn index
    t_phase = list(ep.starts)    # when the current phase started (or will start)
    agent_end = [0.0] * n
    cache = [dict() for _ in range(n)]       # (turn_idx, seg) -> ready time
    inprog = {}                              # (call, turn_idx, seg) -> (finish time)
    workers = [0.0] * W                      # time each worker becomes free
    reactive = []                            # list of (deadline, call, turn_idx, seg)
    pending_reply = [None] * n               # (turn_end, turn) awaiting segments
    used = [set() for _ in range(n)]
    t = 0.0
    horizon = max(ep.starts) + 400.0
    while t < horizon and any(p != "done" for p in ph):
        # Phase transitions
        for c in range(n):
            if ph[c] == "wait" and t >= t_phase[c]:
                ph[c], t_phase[c] = "caller", t
            elif ph[c] == "caller":
                turn = ep.calls[c][ti[c]]
                if t - t_phase[c] >= turn.length:
                    end = t_phase[c] + turn.length
                    a = turn.act
                    segs = [x for x in (g.core[turn.state][a], g.exit[turn.state][a]) if x]
                    for k, sgm in enumerate(segs):
                        if (ti[c], sgm) not in cache[c] and (c, ti[c], sgm) not in inprog:
                            reactive.append((end + k * 0.001, c, ti[c], sgm))
                    pending_reply[c] = (end, turn, segs)
                    ph[c] = "agent"; t_phase[c] = end
            elif ph[c] == "agent" and pending_reply[c] is not None:
                end, turn, segs = pending_reply[c]
                if all((ti[c], sgm) in cache[c] for sgm in segs):
                    bp = g.bridge_play[turn.act]
                    if segs:
                        core_ready = cache[c][(ti[c], segs[0])]
                        core_start = max(end + bp, core_ready)
                        lat = core_start - end
                        dead = core_start - (end + bp)
                        if len(segs) > 1:
                            exit_ready = cache[c][(ti[c], segs[1])]
                            exit_start = max(core_start + g.play[segs[0]], exit_ready)
                            dead += exit_start - (core_start + g.play[segs[0]])
                            reply_end = exit_start + g.play[segs[1]]
                        else:
                            reply_end = core_start + g.play[segs[0]]
                        for sgm in segs:
                            used[c].add((ti[c], sgm))
                    else:  # static reply (goodbye / transfer): always immediate
                        lat, dead, reply_end = bp, 0.0, end + bp + 1.0
                    res.latencies.append(lat); res.dead_air.append(dead)
                    res.zero_wait += dead <= 1e-9
                    pending_reply[c] = None
                    agent_end[c] = reply_end
                    if g.nxt[turn.state][turn.act] < 0 or ti[c] + 1 >= len(ep.calls[c]):
                        ph[c] = "done_after"
                    else:
                        ti[c] += 1
            if ph[c] == "agent" and pending_reply[c] is None and t >= agent_end[c]:
                ph[c], t_phase[c] = "caller", agent_end[c]
            if ph[c] == "done_after" and t >= agent_end[c]:
                ph[c] = "done"
        # Finish jobs
        for key, fin in list(inprog.items()):
            if fin <= t:
                c, k, sgm = key
                cache[c][(k, sgm)] = fin
                res.rendered += g.cost[sgm]
                del inprog[key]
        # Assign free workers
        for w in range(W):
            if workers[w] > t:
                continue
            reactive = [r for r in reactive if (r[2], r[3]) not in cache[r[1]] and (r[1], r[2], r[3]) not in inprog]
            if reactive:
                reactive.sort()
                _, c, k, sgm = reactive.pop(0)
                inprog[(c, k, sgm)] = t + g.cost[sgm]; workers[w] = t + g.cost[sgm]
                continue
            best, best_key = 0.0, None
            for c in range(n):
                cand = _candidates(ep, c, ph[c], ti[c], t, t_phase[c], agent_end[c], pending_reply[c], cache[c], inprog, rem_table, oracle)
                for key, feats in cand:
                    score = policy(feats)
                    if score > best:
                        best, best_key = score, key
            if best_key is not None:
                c, k, sgm = best_key
                inprog[best_key] = t + g.cost[sgm]; workers[w] = t + g.cost[sgm]
        t += DT
    # Waste: rendered for a turn but never played
    for c in range(n):
        for (k, sgm) in cache[c]:
            if (k, sgm) not in used[c]:
                res.wasted += g.cost[sgm]
    return res


def _candidates(ep, c, phase, k, t, t_phase, agent_end, pending, cache, inprog, rem_table, oracle):
    """Speculative jobs for call c's next caller turn, with the features a policy may see."""
    g = ep.graph
    turns = ep.calls[c]
    if phase == "caller":
        turn, elapsed = turns[k], t - t_phase
        until_turn = 0.0
    elif phase == "agent" and pending is None and k < len(turns):
        turn, elapsed = turns[k], 0.0
        until_turn = max(0.0, agent_end - t)
    elif phase == "wait":
        turn, elapsed, until_turn = turns[0], 0.0, max(0.0, t_phase - t)
    else:
        return []
    if oracle:
        b = [0.0] * g.n_acts; b[turn.act] = 1.0
        rem = until_turn + max(0.0, turn.length - elapsed)
    else:
        b = belief(g, turn, elapsed, ep.fam)
        rem = until_turn + rem_table[min(len(rem_table) - 1, int(elapsed / DT))]
    s = turn.state
    cover, count = {}, {}
    live = 0
    for a, pa in enumerate(b):
        if pa <= 1e-4:
            continue
        live += 1
        for sgm in (g.core[s][a], g.exit[s][a]):
            if sgm:
                cover[sgm] = cover.get(sgm, 0.0) + pa
                count[sgm] = count.get(sgm, 0) + 1
    pmax = max(b)
    ent = -sum(p * math.log(p) for p in b if p > 1e-9)
    ranked = sorted(cover.values(), reverse=True)
    out = []
    for sgm, p in cover.items():
        if (k, sgm) in cache or (c, k, sgm) in inprog:
            continue
        cost = g.cost[sgm]
        feats = {"p": p, "cost": cost, "share": count[sgm] / max(1, live), "elapsed": elapsed, "rem": rem,
                 "pmax": pmax, "ent": ent, "is_core": 1.0 if sgm.startswith("c") else 0.0,
                 "slack": rem + 0.75 - cost, "pcov_rank": float(ranked.index(p))}
        out.append(((c, k, sgm), feats))
    return out


def summarize(results: list) -> dict:
    lats = sorted(x for r in results for x in r.latencies)
    dead = [x for r in results for x in r.dead_air]
    n = len(lats)
    return {"turns": n, "p95": lats[int(0.95 * (n - 1))], "mean": sum(lats) / n, "dead_air_mean": sum(dead) / n,
            "zero_wait": sum(r.zero_wait for r in results) / n, "wasted_s": sum(r.wasted for r in results),
            "rendered_s": sum(r.rendered for r in results)}
