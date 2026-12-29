"""bar.py tune | test : study 15, by RULES.md. Uses study 11's own simulator code unchanged for the three older ways."""
import json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
V = os.environ.get("VOICE_REPO") or os.path.expanduser("~/publish/voice-agent-reserve-study")
sys.path[:0] = [V + "/study11", V + "/study9"]
import slow2
from slow2 import sim9, sim2, ms, far, _cand, _time
SPEEDS, WAYS = (1, 2, 3, 4, 5), ("first", "two", "enough", "bar")
CUTS = (0.0, 0.03, 0.06, 0.12, 0.2, 0.3, 0.45, 0.6); PREMIUM = (0.05, 0.1, 0.2, 0.3, 0.45, 0.6)
def run(job):
    seed, slow, way, knob = job
    if way != "bar": return slow2.run(job)
    head, premium = knob; ep = sim9.sim7.make_episode(seed, 10); ep.fam = dict(ep.fam, workers=3 * slow)
    sim9.render_time = lambda *a: _time(*a) * slow; sim9._candidates = _cand
    r = sim9.simulate(ep, lambda f: f["p"] - head - premium * (1 - f["is_head"]))
    return dict(seed=seed, slow=slow, way=way, knob=list(knob), quiet=r.dead_air, first=r.first_gap, lat=r.latencies, work=r.rendered, wasted=r.wasted)
def many(jobs):
    with ProcessPoolExecutor(2) as p: return list(p.map(run, jobs, chunksize=4))
if __name__ == "__main__":
    if sys.argv[1] == "tune":
        L = range(11000, 11040); best = {}
        def pick(v, w, knobs):
            R = many([(s, v, w, k) for k in knobs for s in L]); T = {str(k): ms(R[i * len(L):(i + 1) * len(L)]) for i, k in enumerate(knobs)}
            b = min(knobs, key=lambda k: T[str(k)]); print(v, w, {k: round(x) for k, x in T.items()}, "->", b, flush=True); return b
        for v in SPEEDS:
            for w in WAYS[:3]: best[f"{v} {w}"] = pick(v, w, CUTS)
            best[f"{v} bar"] = pick(v, "bar", [(best[f"{v} first"], p) for p in PREMIUM])
        json.dump(best, open("knobs.json", "w"))
    else:
        few = len(sys.argv) > 2; seeds = range(11040, 11044) if few else range(15000, 15160); K = json.load(open("knobs.json"))
        R = many([(s, v, w, tuple(k) if isinstance(k := K[f"{v} {w}"], list) else k) for v in SPEEDS for w in WAYS for s in seeds])
        if not few: json.dump(R, open("test.json", "w"))
        rng = random.Random(15); q1 = q2 = True
        for v in SPEEDS:
            G = {w: {r["seed"]: r for r in R if r["slow"] == v and r["way"] == w} for w in WAYS}; D = {w: far(G["bar"], G[w], rng) for w in WAYS[:3]}
            ok = lambda w: D[w][2] < 0 if v >= 3 else D[w][0] <= 20
            q1 &= ok("first") and ok("two"); q2 &= ok("enough")
            print(f"{v}x slower, silence in ms:", {w: round(ms(list(x.values()))) for w, x in G.items()}, "| wasted share:", {w: round(sum(r["wasted"] for r in x.values()) / sum(r["work"] for r in x.values()), 2) for w, x in G.items()}, "| higher bar minus", ", ".join("%s %+.0f (%+.0f to %+.0f)" % (w, *d) for w, d in D.items()), flush=True)
        print("1. Beats both fixed rules:", "YES" if q1 else "NO"); print("2. Beats just enough:", "YES" if q2 else "NO")
