"""size14.py: simulator sizing for study 14, with sentence times measured on study 12's machine A. Practice seeds only."""
import json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from statistics import mean
sys.path.insert(0, os.path.expanduser("~/research/voice-study11")); sys.argv = ["x", "none"]
import slow2, sim9, sim2, policies2 as P2
D = json.load(open(os.path.expanduser("~/research/voice-study12/out-a/study12-machine-a.json")))
for n in (1, 2): sim2.FAMILIES[f"C{n}"] = dict(sim2.FAMILIES["S3"], calls=n, workers=3)
CUTS = (0.0, 0.03, 0.06, 0.12, 0.2, 0.3)
def run(job):
    seed, n, k, way, cut = job; base = sim9.sim7.make_episode; ep = base(seed, n) if n in (4, 6) else sim2.make_episode(seed, f"C{n}"); r = random.Random(f"{seed}-{n}")
    for c in ep.calls:
        for t in c:
            if not hasattr(t, "switch"): t.switch = 0.3 + 0.4 * r.random()
    g = ep.graph
    for s in g.text: sim9.SOLO[g.text[s]] = k * D["cost"][g.text[s]]; g.play[s] = D["play"][g.text[s]]
    sim9.sim7.make_episode = lambda a, b: ep
    try: return dict(slow2.run((seed, 1, way, cut)), n=n, k=k, cut=cut)
    finally: sim9.sim7.make_episode = base
if __name__ == "__main__":
    rng = random.Random(14); W = ("first", "two", "enough"); LOADS = [(1, 1), (1, 2), (1.5, 1), (2, 1), (2, 2), (3, 1)]
    with ProcessPoolExecutor(3) as p: R = list(p.map(run, [(s, n, k, w, c) for k, n in LOADS for w in W for c in CUTS for s in range(14000, 14040)], chunksize=20))
    best = {}
    for k, n in LOADS:
        for w in W:
            T = {c: slow2.ms([r for r in R if (r["k"], r["n"], r["way"], r["cut"]) == (k, n, w, c)]) for c in CUTS}; best[k, n, w] = min(T, key=T.get)
    with ProcessPoolExecutor(3) as p: R = list(p.map(run, [(s, n, k, w, best[k, n, w]) for k, n in LOADS for w in W for s in range(14100, 14220)], chunksize=10))
    for k, n in LOADS:
        G = {w: {r["seed"]: r for r in R if (r["k"], r["n"], r["way"]) == (k, n, w)} for w in W}
        print(f"about {1.21*k:.1f} s per second, {n} caller(s):", {w: (round(slow2.ms(list(G[w].values()))), best[k, n, w]) for w in W}, "| enough minus two %+.0f (%+.0f to %+.0f)" % slow2.diff(G["enough"], G["two"], rng), "| minus first %+.0f (%+.0f to %+.0f)" % slow2.diff(G["enough"], G["first"], rng), "| sentences", round(mean(r["opening"] for r in G["enough"].values()), 2), flush=True)
