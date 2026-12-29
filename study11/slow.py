"""slow.py tune | test : study 11, by RULES.md."""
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
    seed, slow, way, margin = job; ep = sim9.sim7.make_episode(seed, 10); ep.fam = dict(ep.fam, workers=3 * slow); g = ep.graph
    sim9.render_time = lambda *a: _time(*a) * slow; M = {}
    def cands(ep, c, ph, k, t, tp, ae, pending, *rest):
        out = _cand(ep, c, ph, k, t, tp, ae, pending, *rest)
        if way != "enough" or not out: return out
        turn = ep.calls[c][k if ph == "caller" or ph == "agent" else 0]; b = sim2.belief(g, turn, t - tp if ph == "caller" else 0.0, ep.fam); need = {}
        for a, pa in enumerate(b):
            segs = g.pieces[turn.state][a]
            if pa <= 1e-4 or not segs: continue
            if (turn.state, a) not in M: M[turn.state, a] = opening(g, segs, g.bridge_play[a], slow, margin)
            for s in segs[:M[turn.state, a]]: need[s] = need.get(s, 0.0) + pa
        for key, f in out: f["need"] = need.get(key[2], 0.0)
        return out
    sim9._candidates = cands; pol = {"whole": lambda: P2.top_k(9), "first": lambda: P2.first_sentence_only(0.06), "enough": lambda: just_enough(0.06)}[way]()
    r = sim9.simulate(ep, pol); mm = [opening(g, s, g.bridge_play[a], slow, margin) for row in g.pieces for a, s in enumerate(row) if s]
    return dict(seed=seed, slow=slow, way=way, margin=margin, quiet=r.dead_air, first=r.first_gap, lat=r.latencies, work=r.rendered, wasted=r.wasted, opening=mean(mm))
def many(jobs):
    with ProcessPoolExecutor(3) as p: return list(p.map(run, jobs, chunksize=2))
def ms(rows): return 1000 * sum(sum(r["quiet"]) for r in rows) / sum(len(r["quiet"]) for r in rows)
def diff(A, B, rng):
    ids = sorted(A); f = lambda S: ms([A[s] for s in S]) - ms([B[s] for s in S]); d = sorted(f([rng.choice(ids) for _ in ids]) for _ in range(2000)); return f(ids), d[50], d[1949]
if __name__ == "__main__":
    if sys.argv[1] == "tune":
        R = many([(s, v, "enough", m) for m in MARGINS for v in SPEEDS for s in range(11000, 11020)]); T = {m: mean(ms([r for r in R if r["margin"] == m and r["slow"] == v]) for v in SPEEDS) for m in MARGINS}
        for m in MARGINS: print(m, round(T[m], 1), [round(ms([r for r in R if r["margin"] == m and r["slow"] == v])) for v in SPEEDS])
        json.dump({"margin": min(T, key=T.get), "scores": T}, open("margin.json", "w")); print("picked", min(T, key=T.get))
    else:
        m = json.load(open("margin.json"))["margin"]; R = many([(s, v, w, m) for v in SPEEDS for w in ("whole", "first", "enough") for s in range(11100, 11140)]); json.dump(R, open("test.json", "w")); rng = random.Random(11); P1, P2_, win = [], True, False
        print("margin", m, "| silence per reply in ms, lower is better")
        for v in SPEEDS:
            G = {w: {r["seed"]: r for r in R if r["slow"] == v and r["way"] == w} for w in ("whole", "first", "enough")}; S = {w: ms(list(x.values())) for w, x in G.items()}; best = min(("whole", "first"), key=S.get)
            a, b = diff(G["first"], G["whole"], rng), diff(G["enough"], G[best], rng); o = diff(G["enough"], G["first" if best == "whole" else "whole"], rng); P1.append(a); P2_ &= b[2] < 20; win |= b[2] < 0 and o[2] < 0
            print(f"{v}x slower: whole {S['whole']:.0f}, first {S['first']:.0f}, enough {S['enough']:.0f} | first-whole %+.0f (%+.0f to %+.0f) | enough-best(%s) %+.0f (%+.0f to %+.0f)" % (*a, best, *b), "| speech made", {w: round(sum(r["work"] for r in x.values())) for w, x in G.items()}, "| sentences prepared", round(mean(r["opening"] for r in G["enough"].values()), 2))
        print("P1:", "YES" if P1[-1][0] > P1[0][0] and all(x[1] > 0 for x in P1[3:]) else "NO"); print("P2:", "YES" if P2_ and win else "NO")
