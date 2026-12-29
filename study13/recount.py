"""Study 13 again from the raw rows, written separately from score13.py. Looking only: the per-seed parts were not in the written rules."""
import json, sys
import numpy as np
D = [json.load(open(f)) for f in sys.argv[1:]]; rng = np.random.default_rng(5); q = lambda v: np.sort(v)[int(.95 * (len(v) - 1))]
S = []
for d in D:
    rows = {(r["seed"], r["arm"]): r for r in d["rows"]}
    for s in sorted({k[0] for k in rows}):
        got = {a: {f: np.array(rows[s, a][f], float)[np.array(rows[s, a]["content"], bool)] * 1000 for f in ("lat", "extra")} for a in ("whole", "first")}; S.append((d["name"], s, got))
def pooled(P, f, stat): return stat(np.concatenate([g["first"][f] for *_, g in P])) - stat(np.concatenate([g["whole"][f] for *_, g in P]))
by = {n: [p for p in S if p[0] == n] for n in dict.fromkeys(p[0] for p in S)}
boot = [pooled([P[i] for P in by.values() for i in rng.integers(0, len(P), len(P))], "lat", q) for _ in range(2000)]
print(f"p95 wait, first minus whole: {pooled(S, 'lat', q):+.0f} ms ({np.percentile(boot, 2.5):+.0f} to {np.percentile(boot, 97.5):+.0f})")
one = np.array([q(g["first"]["lat"]) - q(g["whole"]["lat"]) for *_, g in S]); half = np.array([np.median(g["first"]["lat"]) - np.median(g["whole"]["lat"]) for *_, g in S])
print(f"seed by seed: p95 lower with first in {(one < 0).sum()}, the same in {(one == 0).sum()}, higher in {(one > 0).sum()} of {len(one)}; middle seed {np.median(one):+.0f} ms, range {one.min():+.0f} to {one.max():+.0f}")
over = np.array([g["whole"]["extra"].mean() for *_, g in S]); fo = np.array([g["first"]["extra"].mean() for *_, g in S])
print(f"average extra wait by seed: whole replies middle {np.median(over):.0f} ms, highest {over.max():.0f}; first sentence middle {np.median(fo):.0f} ms, highest {fo.max():.0f}")
top = np.argsort(-one)[:5]; print("five seeds that hurt first most:", [(S[i][0], S[i][1], round(one[i]), "whole", round(over[i]), "first", round(fo[i])) for i in top])
order = np.array([next(r["position"] for d in D for r in d["rows"] if r["seed"] == s and r["arm"] == "first") for _, s, _ in S]); print("first ran first:", (order == 0).sum(), "mean gap", round(one[order == 0].mean()), "| ran second:", (order == 1).sum(), "mean gap", round(one[order == 1].mean()))
