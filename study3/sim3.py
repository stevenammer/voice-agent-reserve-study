"""Study 3: study 2's simulator at N simultaneous calls on 3 Piper workers, plus the per-piece features the conformal
policy needs (bmax = highest belief among the acts a piece serves; bucket = elapsed-time bucket). sim2 is reused as-is;
only its candidate builder is extended (same features plus two)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "study2"))
import sim2  # noqa: E402
from sim import DT, belief  # noqa: E402

NS = (4, 6, 8, 10, 12, 14)
EDGES = (0.5, 1.0, 1.5, 2.0, 3.0)   # bucket 0 = elapsed 0; 1..5 = (0,.5],(.5,1],(1,1.5],(1.5,2],(2,3]; 6 = (3,inf)
for N in NS:
    sim2.FAMILIES[f"C{N}"] = dict(sim2.FAMILIES["S3"], calls=N, workers=3)


def bucket(elapsed):
    if elapsed <= 1e-9:
        return 0
    for i, e in enumerate(EDGES):
        if elapsed <= e + 1e-9:
            return i + 1
    return len(EDGES) + 1


def make_episode(seed, N):
    ep = sim2.make_episode(seed, f"C{N}")
    ep.starts = [i * 8.0 / N for i in range(N)]
    return ep


_orig = sim2._candidates


def _candidates(ep, c, phase, k, t, t_phase, agent_end, pending, cache, inprog, rem_table, oracle):
    out = _orig(ep, c, phase, k, t, t_phase, agent_end, pending, cache, inprog, rem_table, oracle)
    if not out:
        return out
    g, turns = ep.graph, ep.calls[c]
    elapsed = (t - t_phase) if phase == "caller" else 0.0
    turn = turns[k] if phase != "wait" else turns[0]
    b = [0.0] * g.n_acts if oracle else belief(g, turn, elapsed, ep.fam)
    if oracle:
        b[turn.act] = 1.0
    bmax = {}
    for a, pa in enumerate(b):
        for sgm in g.pieces[turn.state][a]:
            bmax[sgm] = max(bmax.get(sgm, 0.0), pa)
    bk = bucket(elapsed)
    for key, f in out:
        f["bmax"] = bmax.get(key[2], 0.0); f["bucket"] = bk
    return out


sim2._candidates = _candidates   # simulate() looks this name up at call time
simulate, summarize = sim2.simulate, sim2.summarize


def calibration_samples(episodes):
    """Per bucket, one true-act belief per caller turn: at its first tick (j*DT, j>=1) in the bucket; bucket 0 at elapsed 0."""
    per = {i: [] for i in range(len(EDGES) + 2)}
    for ep in episodes:
        g = ep.graph
        for turns in ep.calls:
            for turn in turns:
                per[0].append(belief(g, turn, 0.0, ep.fam)[turn.act])
                seen, j = set(), 1
                while j * DT < turn.length:
                    e = j * DT; bk = bucket(e)
                    if bk not in seen:
                        seen.add(bk); per[bk].append(belief(g, turn, e, ep.fam)[turn.act])
                    j += 1
    return per


def conformal_thresholds(samples, alpha):
    q = {}
    for bk, xs in samples.items():
        xs = sorted(xs); n = len(xs); idx = math.floor(alpha * (n + 1))
        q[bk] = 0.0 if idx < 1 else xs[idx - 1]
    return q


def coverage(samples, q):
    return {bk: (sum(1 for x in xs if x >= q[bk]) / len(xs) if xs else None, len(xs)) for bk, xs in samples.items()}


def conformal_policy(q):
    return lambda f: (f["p"] + 1.0) if (f["is_head"] and f["bmax"] >= q[f["bucket"]]) else -1.0
