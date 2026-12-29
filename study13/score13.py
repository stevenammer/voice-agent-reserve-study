"""score13.py FILE... : scores study 13 by PREREGISTRATION.md."""
import json, random, sys
from statistics import mean
M = [json.load(open(f)) for f in sys.argv[1:] if f != '--smoke']; r = random.Random(1313)
def p95(v): return sorted(v)[int(.95 * (len(v) - 1))]
def pairs(d):
    by = {}
    for x in d["rows"]: by.setdefault(x["seed"], {})[x["arm"]] = x
    assert all(set(v) == {"whole", "first"} for v in by.values()), "missing half a pair"; return [by[s] for s in sorted(by)]
def pool(P, arm, f):
    if f == "gaps": return [d - e for p in P for d, e in zip(p[arm]["dead"], p[arm]["extra"])]  # "dead" also counts the wait before the first sentence
    if f in ("lat", "extra"): return [x for p in P for x, real in zip(p[arm][f], p[arm]["content"]) if real]  # replies with no real sentence have no wait to measure
    return [x for p in P for x in p[arm][f]]
def test(groups, stat, f):
    d = lambda G: stat(pool(G, "first", f)) - stat(pool(G, "whole", f)); flat = [p for g in groups for p in g]
    B = sorted(d([r.choice(g) for g in groups for _ in g]) for _ in range(2000)); return tuple(1000 * x for x in (d(flat), B[50], B[1949]))
PLAN = {"machine-a": range(13500, 13530), "machine-b": range(13600, 13630)}
def whole_run(d):
    want = sorted((s, a) for s in PLAN[d["name"]] for a in ("whole", "first")); got = sorted((x["seed"], x["arm"]) for x in d["rows"]); assert got == want[:len(got)] and len(got) >= 40 and len(got) % 2 == 0, f"{d['name']}: not the planned seeds in order, once each, at least 20"; return d
if "--smoke" in sys.argv: pass
else: assert sorted(d["name"] for d in M) == sorted(PLAN), "need both machines, once each"; [whole_run(d) for d in M]
G = [pairs(d) for d in M]; slack = [1000 * mean(pool(g, "whole", "extra")) < 5 for g in G]; flat = [p for g in G for p in g]
for d, g, quiet in zip(M, G, slack):
    print(f"\n{d['name']}: {d['cpu']}, {d['cores']} processors, {len(g)} seeds, {len(pool(g, 'whole', 'lat'))} turns each way, {d['calls']} callers{', NOT LOADED ENOUGH' if quiet else ''}")
    print("  p95 wait, first minus whole: %+.0f ms (%+.0f to %+.0f)" % test([g], p95, "lat"))
if all(slack): print("\nMain question: NOT LOADED ENOUGH, unanswered"); sys.exit()
G = [g for g, q in zip(G, slack) if not q]; flat = [p for g in G for p in g]  # a machine that wasn't busy says nothing either way
print(f"\nCOUNTED: {len(flat)} seeds from {len(G)} machine(s)")
for arm in ("whole", "first"):
    w = pool(flat, arm, "renders"); c = pool(flat, arm, "concurrency")
    print(f"  {arm:5} p95 wait {1000*p95(pool(flat, arm, 'lat')):.0f} ms | mean wait {1000*mean(pool(flat, arm, 'lat')):.0f} | mean extra {1000*mean(pool(flat, arm, 'extra')):.0f} | silence inside replies {1000*mean(pool(flat, arm, 'gaps')):.0f} | speech work {sum(w):.0f} s | all 3 busy {c.count(3)/len(c):.0%}")
a, lo, hi = test(G, p95, "lat"); e = test(G, mean, "extra"); s = test(G, mean, "gaps")
print("  p95 wait: %+.0f ms (%+.0f to %+.0f)" % (a, lo, hi)); print("  mean extra wait: %+.0f ms (%+.0f to %+.0f)" % e); print("  silence inside replies: %+.0f ms (%+.0f to %+.0f)" % s)
print("  seeds where first was faster at p95:", sum(p95(p["first"]["lat"]) < p95(p["whole"]["lat"]) for p in flat), "of", len(flat))
v = "NOT LOADED ENOUGH, unanswered" if all(slack) else "YES" if hi < 0 else "NO" if lo > 0 or (lo > -25 and hi < 25) else "CAN'T TELL"; print("\nMain question:", v + (", but it's a TRADE: silence rose" if v == "YES" and s[0] > 100 else ""))
