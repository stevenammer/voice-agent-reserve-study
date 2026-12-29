"""slow2.py tune | test : study 11 round 2, by RULES2.md."""
import json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from statistics import mean
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, V + "/study9")
import sim9, sim2, policies2 as P2
SPEEDS, MARGINS = (1, 2, 3, 4, 5), (0.0, 0.5, 1.0, 2.0)
_cand, _time = sim2._candidates, sim9.render_time
def opening(g, segs, bridge, slow, margin):
    """Fewest sentences to have ready so the rest, made one after another from the end of the turn, always arrive in time."""
    r = [sim9.SOLO[g.text[s]] * slow for s in segs]; p = [g.play[s] for s in segs]
    for m in range(1, len(segs)):
        if all(sum(r[m:j + 1]) + margin <= bridge + sum(p[:j]) for j in range(m, len(segs))): return m
    return len(segs)
def just_enough(theta): return lambda f: f["need"] + 1e-6 * f["is_head"] if f["need"] > theta else 0.0
def run(job):
    seed, slow, way, knob = job; margin = 0.0; ep = sim9.sim7.make_episode(seed, 10); ep.fam = dict(ep.fam, workers=3 * slow); g = ep.graph
    sim9.render_time = lambda *a: _time(*a) * slow; M = {}
    def cands(ep, c, ph, k, t, tp, ae, pending, *rest):
        out = _cand(ep, c, ph, k, t, tp, ae, pending, *rest)
        for key, f in out: f["two"] = float(key[2][0] in "hr")
        if way != "enough" or not out: return out
        turn = ep.calls[c][k if ph == "caller" or ph == "agent" else 0]; b = sim2.belief(g, turn, t - tp if ph == "caller" else 0.0, ep.fam); need = {}
        for a, pa in enumerate(b):
            segs = g.pieces[turn.state][a]
            if pa <= 1e-4 or not segs: continue
            if (turn.state, a) not in M: M[turn.state, a] = opening(g, segs, g.bridge_play[a], slow, margin)
            for s in segs[:M[turn.state, a]]: need[s] = need.get(s, 0.0) + pa
        for key, f in out: f["need"] = need.get(key[2], 0.0)
        return out
    sim9._candidates = cands; pol = {"whole": lambda: P2.top_k(knob), "first": lambda: P2.first_sentence_only(knob), "two": lambda: (lambda f: f["p"] * (f["two"]) + 1e-6 * f["is_head"] - knob), "enough": lambda: just_enough(knob)}[way]()
    r = sim9.simulate(ep, pol); mm = [opening(g, s, g.bridge_play[a], slow, margin) for row in g.pieces for a, s in enumerate(row) if s]
    return dict(seed=seed, slow=slow, way=way, knob=knob, quiet=r.dead_air, first=r.first_gap, lat=r.latencies, work=r.rendered, wasted=r.wasted, opening=mean(mm))
def many(jobs):
    with ProcessPoolExecutor(3) as p: return list(p.map(run, jobs, chunksize=2))
def ms(rows): return 1000 * sum(sum(r["quiet"]) for r in rows) / sum(len(r["quiet"]) for r in rows)
def diff(A, B, rng):
    ids = sorted(A); f = lambda S: ms([A[s] for s in S]) - ms([B[s] for s in S]); d = sorted(f([rng.choice(ids) for _ in ids]) for _ in range(2000)); return f(ids), d[50], d[1949]
WAYS = ("whole", "first", "two", "enough"); CUTS = (0.0, 0.03, 0.06, 0.12, 0.2, 0.3); KNOBS = {"whole": (3, 5, 7, 9, 12, 16), "first": CUTS, "two": CUTS, "enough": CUTS}
def far(A, B, rng):
    ids = sorted(A); f = lambda S: ms([A[s] for s in S]) - ms([B[s] for s in S]); d = sorted(f([rng.choice(ids) for _ in ids]) for _ in range(10000)); return f(ids), d[28], d[9971]
if __name__ == "__main__":
    if sys.argv[1] == "tune":
        R = many([(s, v, w, k) for v in SPEEDS for w in WAYS for k in KNOBS[w] for s in range(11000, 11040)]); best = {}
        for v in SPEEDS:
            for w in WAYS: T = {k: ms([r for r in R if (r["slow"], r["way"], r["knob"]) == (v, w, k)]) for k in KNOBS[w]}; best[f"{v} {w}"] = min(T, key=T.get); print(v, w, {k: round(x) for k, x in T.items()}, "->", best[f"{v} {w}"])
        json.dump(best, open("knobs2.json", "w"))
    elif sys.argv[1] == "test":
        K = json.load(open("knobs2.json")); R = many([(s, v, w, K[f"{v} {w}"]) for v in SPEEDS for w in WAYS for s in range(11200, 11280)]); json.dump(R, open("test2.json", "w")); rng = random.Random(22); good = True
        for v in SPEEDS:
            G = {w: {r["seed"]: r for r in R if r["slow"] == v and r["way"] == w} for w in WAYS}; D = {w: far(G["enough"], G[w], rng) for w in WAYS[:3]}; good &= all(d[2] < 0 if v >= 3 else d[0] <= 20 for d in D.values())
            print(f"{v}x slower, silence in ms:", {w: round(ms(list(x.values()))) for w, x in G.items()}, "| just enough minus", ", ".join("%s %+.0f (%+.0f to %+.0f)" % (w, *d) for w, d in D.items()))
        print("Holds up in a fair fight:", "YES" if good else "NO")
