"""Study 2 simulator: sentence-level streaming replies with render times drawn from measured Piper rows.

Same caller/predictor model and graph shape as ../sim.py (imported, not copied), with each core split into a head
sentence and a rest sentence, and streaming playback. A policy sees only the features built here.
"""
from __future__ import annotations

import glob
import json
import math
import os
import random
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from sim import DT, _dirichlet, _cond_remaining_table, Turn, belief  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

FAMILIES = {
    "A": dict(states=(6, 9), acts=8, cores=(2, 4), alpha=0.6, decoy=0.15, gamma=(0.8, 1.6), turn_med=2.6, turn_sig=0.55,
              calls=2, workers=1, turns=(8, 12), quality=(0.55, 1.0)),
    "S1": dict(states=(6, 9), acts=8, cores=(2, 4), alpha=0.6, decoy=0.35, gamma=(0.8, 1.6), turn_med=2.6, turn_sig=0.55,
               calls=2, workers=1, turns=(8, 12), quality=(0.55, 1.0)),
    "S2": dict(states=(6, 9), acts=8, cores=(2, 4), alpha=0.6, decoy=0.15, gamma=(0.8, 1.6), turn_med=3.6, turn_sig=0.6,
               calls=3, workers=2, turns=(8, 12), quality=(0.55, 1.0)),
    "S3": dict(states=(9, 13), acts=10, cores=(3, 6), alpha=0.9, decoy=0.15, gamma=(0.6, 2.0), turn_med=2.2, turn_sig=0.5,
               calls=4, workers=3, turns=(8, 12), quality=(0.5, 1.0)),
}
_MEASURED_FILES = {1: ["tts_solo.json"], 2: ["tts_c2_a.json", "tts_c2_b.json"], 3: ["tts_c3_a.json", "tts_c3_b.json", "tts_c3_c.json"]}
_ROWS = {}


def measured(workers):
    if workers not in _ROWS:
        rows = [r for f in _MEASURED_FILES[workers] for r in json.load(open(os.path.join(HERE, "results", f)))["rows"]]
        _ROWS[workers] = {part: [r for r in rows if r["part"] == part] for part in ("head", "core_rest", "exit", "bridge")}
    return _ROWS[workers]


@dataclass
class Graph:
    n_states: int
    n_acts: int
    prior: list
    truth: list
    pieces: list          # pieces[s][a] -> list of segment ids in play order ([] = static reply)
    nxt: list
    cost: dict
    play: dict
    bridge_play: list
    text: dict = field(default_factory=dict)   # segment id -> sentence (used only by the real-CPU harness)


def make_graph(rng, fam) -> Graph:
    M = measured(fam["workers"])
    S, A = rng.randint(*fam["states"]), fam["acts"]
    prior, truth, pieces, nxt, cost, play, text = [], [], [], [], {}, {}, {}
    for s in range(S):
        p = _dirichlet(rng, A, fam["alpha"])
        p[A - 1] *= 0.25 if s < S - 2 else 2.0
        z = sum(p); p = [x / z for x in p]
        prior.append(p)
        noisy = [max(1e-6, x * math.exp(rng.gauss(0, 0.35))) for x in p]
        z = sum(noisy); truth.append([x / z for x in noisy])
        cores = []
        for k in range(rng.randint(*fam["cores"])):
            h, r = f"h{s}_{k}", f"r{s}_{k}"
            hr = rng.choice(M["head"])
            rr = rng.choice([x for x in M["core_rest"] if x["reply"] == hr["reply"]])
            cost[h], play[h] = hr["render_s"], hr["audio_s"]
            cost[r], play[r] = rr["render_s"], rr["audio_s"]
            text[h], text[r] = hr["text"], rr["text"]
            cores.append((h, r))
        prow, nrow = [], []
        for a in range(A):
            if a == A - 1:
                prow.append([]); nrow.append(-1); continue
            h, r = rng.choice(cores)
            t = min(S - 1, max(0, s + rng.choice([0, 1, 1, 2, -1])))
            x = f"x{s}_{t}"
            if x not in cost:
                xr = rng.choice(M["exit"])
                cost[x], play[x] = xr["render_s"], xr["audio_s"]
                text[x] = xr["text"]
            prow.append([h, r, x]); nrow.append(t)
        pieces.append(prow); nxt.append(nrow)
    bridge = [rng.choice(M["bridge"])["audio_s"] for _ in range(A)]
    return Graph(S, A, prior, truth, pieces, nxt, cost, play, bridge, text)


@dataclass
class Episode:
    graph: Graph
    calls: list
    starts: list
    fam: dict


def make_episode(seed: int, family: str) -> Episode:
    fam = FAMILIES[family]
    rng = random.Random(seed * 7919 + sum(map(ord, family)) * 131 + 2)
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


FEATURES = ("p", "cost", "share", "elapsed", "rem", "pmax", "ent", "is_core", "is_head", "slack", "pcov_rank")


@dataclass
class Result:
    latencies: list = field(default_factory=list)
    dead_air: list = field(default_factory=list)
    wasted: float = 0.0
    rendered: float = 0.0
    zero_wait: int = 0


def playback(g, end, act, segs, ready):
    """Streaming: bridge, then each sentence as soon as it's ready and the previous ended. Returns (lat, dead, reply_end)."""
    bp = g.bridge_play[act]
    if not segs:
        return bp, 0.0, end + bp + 1.0
    t_free = end + bp
    start0 = max(t_free, ready[0])
    lat, dead, t_cur = start0 - end, start0 - t_free, start0 + g.play[segs[0]]
    for sgm, rd in zip(segs[1:], ready[1:]):
        st = max(t_cur, rd)
        dead += st - t_cur
        t_cur = st + g.play[sgm]
    return lat, dead, t_cur


def simulate(ep: Episode, policy, oracle: bool = False) -> Result:
    g, fam = ep.graph, ep.fam
    rem_table = _cond_remaining_table(fam["turn_med"], fam["turn_sig"])
    W, n = fam["workers"], len(ep.calls)
    res = Result()
    ph, ti, t_phase = ["wait"] * n, [0] * n, list(ep.starts)
    agent_end = [0.0] * n
    cache = [dict() for _ in range(n)]
    inprog, workers, reactive = {}, [0.0] * W, []
    pending = [None] * n
    used = [set() for _ in range(n)]
    t, horizon = 0.0, max(ep.starts) + 600.0
    while t < horizon and any(p != "done" for p in ph):
        for c in range(n):
            if ph[c] == "wait" and t >= t_phase[c]:
                ph[c], t_phase[c] = "caller", t
            elif ph[c] == "caller":
                turn = ep.calls[c][ti[c]]
                if t - t_phase[c] >= turn.length:
                    end = t_phase[c] + turn.length
                    segs = g.pieces[turn.state][turn.act]
                    dl = end + g.bridge_play[turn.act]
                    for sgm in segs:  # just-in-time, earliest deadline first, shared by every policy
                        if (ti[c], sgm) not in cache[c] and (c, ti[c], sgm) not in inprog:
                            reactive.append((dl, c, ti[c], sgm))
                        dl += g.play[sgm]
                    pending[c] = (end, turn, segs)
                    ph[c], t_phase[c] = "agent", end
            elif ph[c] == "agent" and pending[c] is not None:
                end, turn, segs = pending[c]
                if all((ti[c], sgm) in cache[c] for sgm in segs):
                    lat, dead, reply_end = playback(g, end, turn.act, segs, [cache[c][(ti[c], x)] for x in segs])
                    for sgm in segs:
                        used[c].add((ti[c], sgm))
                    res.latencies.append(lat); res.dead_air.append(dead); res.zero_wait += dead <= 1e-9
                    pending[c], agent_end[c] = None, reply_end
                    if g.nxt[turn.state][turn.act] < 0 or ti[c] + 1 >= len(ep.calls[c]):
                        ph[c] = "done_after"
                    else:
                        ti[c] += 1
            if ph[c] == "agent" and pending[c] is None and t >= agent_end[c]:
                ph[c], t_phase[c] = "caller", agent_end[c]
            if ph[c] == "done_after" and t >= agent_end[c]:
                ph[c] = "done"
        for key, fin in list(inprog.items()):
            if fin <= t:
                c, k, sgm = key
                cache[c][(k, sgm)] = fin
                res.rendered += g.cost[sgm]
                del inprog[key]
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
                for key, feats in _candidates(ep, c, ph[c], ti[c], t, t_phase[c], agent_end[c], pending[c], cache[c], inprog, rem_table, oracle):
                    sc = policy(feats)
                    if sc > best:
                        best, best_key = sc, key
            if best_key is not None:
                c, k, sgm = best_key
                inprog[best_key] = t + g.cost[sgm]; workers[w] = t + g.cost[sgm]
        t += DT
    for c in range(n):
        for (k, sgm) in cache[c]:
            if (k, sgm) not in used[c]:
                res.wasted += g.cost[sgm]
    return res


def _candidates(ep, c, phase, k, t, t_phase, agent_end, pending, cache, inprog, rem_table, oracle):
    g, turns = ep.graph, ep.calls[c]
    if phase == "caller":
        turn, elapsed, until_turn = turns[k], t - t_phase, 0.0
    elif phase == "agent" and pending is None and k < len(turns):
        turn, elapsed, until_turn = turns[k], 0.0, max(0.0, agent_end - t)
    elif phase == "wait":
        turn, elapsed, until_turn = turns[0], 0.0, max(0.0, t_phase - t)
    else:
        return []
    if oracle:
        b = [0.0] * g.n_acts; b[turn.act] = 1.0
        rem = until_turn + max(0.0, turn.length - elapsed)
    else:
        # Predictors that model elapsed evidence need the distribution for
        # this episode, not a module-level default family.
        b = belief(g, turn, elapsed, ep.fam)
        rem = until_turn + rem_table[min(len(rem_table) - 1, int(elapsed / DT))]
    s = turn.state
    cover, count, live = {}, {}, 0
    for a, pa in enumerate(b):
        if pa <= 1e-4:
            continue
        live += 1
        for sgm in g.pieces[s][a]:
            cover[sgm] = cover.get(sgm, 0.0) + pa
            count[sgm] = count.get(sgm, 0) + 1
    if not cover:
        return []
    pmax = max(b)
    ent = -sum(p * math.log(p) for p in b if p > 1e-9)
    ranked = sorted(cover.values(), reverse=True)
    out = []
    for sgm, p in cover.items():
        if (k, sgm) in cache or (c, k, sgm) in inprog:
            continue
        cost = g.cost[sgm]
        out.append(((c, k, sgm), {"p": p, "cost": cost, "share": count[sgm] / max(1, live), "elapsed": elapsed, "rem": rem,
                                  "pmax": pmax, "ent": ent, "is_core": 0.0 if sgm[0] == "x" else 1.0,
                                  "is_head": 1.0 if sgm[0] == "h" else 0.0, "slack": rem + 0.75 - cost,
                                  "pcov_rank": float(ranked.index(p))}))
    return out


def summarize(results):
    lats = sorted(x for r in results for x in r.latencies)
    dead = [x for r in results for x in r.dead_air]
    n = len(lats)
    return {"turns": n, "p95": lats[int(0.95 * (n - 1))], "mean": sum(lats) / n, "dead_air_mean": sum(dead) / n,
            "zero_wait": sum(r.zero_wait for r in results) / n, "wasted_s": sum(r.wasted for r in results),
            "rendered_s": sum(r.rendered for r in results)}
