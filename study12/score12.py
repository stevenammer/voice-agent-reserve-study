"""score12.py FILE FILE : scores study 12 by PREREGISTRATION.md."""
import json, random, sys
from statistics import mean
PLAN = {"machine-a": range(13000, 13060), "machine-b": range(13100, 13160)}; W = ("whole", "first", "enough"); M = [json.load(open(f)) for f in sys.argv[1:]]; r = random.Random(1212); G = []
assert len({d["name"] for d in M}) == len(M) and all(d["name"] in PLAN for d in M)
def ms(S, w, f="quiet"): return 1000 * sum(sum(s[w][f]) for s in S) / sum(len(s[w][f]) for s in S)
def diff(groups, w, f="quiet"):
    d = lambda g: ms(g, "enough", f) - ms(g, w, f); b = sorted(d([r.choice(x) for x in groups for _ in x]) for _ in range(2000)); return d([s for x in groups for s in x]), b[50], b[1949]
for d in M:
    by = {}
    for x in d["rows"]: assert x["seed"] in PLAN[d["name"]] and x["way"] not in by.setdefault(x["seed"], {}); by[x["seed"]][x["way"]] = x
    S = [by[s] for s in sorted(by) if len(by[s]) == 3]; ok = len(S) == 60 or len(S) >= 40; use = ok and d["rate"] >= 1.1
    print(f"{d['name']}: {d['cpu']}, {d['rate']:.2f} s to make 1 s of speech, {d['calls']} caller(s), {len(S)} of 60 seeds{'' if use else ', LEFT OUT'}")
    if S: print("  silence per reply, ms:", {w: round(ms(S, w)) for w in W}, "| before the first sentence:", {w: round(ms(S, w, "first")) for w in W}, "| speech made, s:", {w: round(sum(s[w]["work"] for s in S)) for w in W}, "| sentences prepared", round(mean(s["enough"]["opening"] for s in S), 2))
    if S: print("  just enough minus first %+.0f (%+.0f to %+.0f), minus whole" % diff([S], "first"), "%+.0f (%+.0f to %+.0f)" % diff([S], "whole"))
    if use: G.append(S)
if not G: sys.exit("nothing to score")
print(f"\nCOUNTED: {sum(map(len, G))} seeds, {len(G)} machine(s)"); V = []
for q, w in (("Q1, against first only", "first"), ("Q2, against whole", "whole")):
    a, lo, hi = diff(G, w); v = "YES" if hi < 0 else "NO, it loses" if lo > 0 else "CAN'T TELL"; V.append(v); print(f"  {q}: {a:+.0f} ms ({lo:+.0f} to {hi:+.0f}) {v}")
print("\nThe new way wins:", "YES" if V == ["YES", "YES"] else "NOT SHOWN")
