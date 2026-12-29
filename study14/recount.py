"""Counts study 14 again from the raw rows, sharing no code with score14.py. Ranges use a different random stream."""
import collections, json, random, sys
D = {}
for f in sys.argv[1:]:
    d = json.load(open(f)); D[d["name"][-1]] = d
def table(ks): # seed -> way -> (silence, replies)
    T = {}
    for k in ks:
        for r in D[k]["rows"]: T.setdefault((k, r["seed"]), {})[r["way"]] = (sum(r["quiet"]), len(r["quiet"]))
    return {s: v for s, v in T.items() if len(v) == 3}
def avg(T, S, w): return 1000 * sum(T[s][w][0] for s in S) / sum(T[s][w][1] for s in S)
g = random.Random(99)
for name, ks in (("plain", "ab"), ("slowed", "cd")):
    T = table(ks); print(name, "seeds", len(T), {w: round(avg(T, T, w), 1) for w in ("first", "two", "enough")})
    for w in ("two", "first"):
        B = []
        for _ in range(10000):
            S = [s for k in ks for s in g.choices([x for x in T if x[0] == k], k=sum(x[0] == k for x in T))]; B.append(avg(T, S, "enough") - avg(T, S, w))
        B.sort(); better = sum(T[s]["enough"][0] < T[s][w][0] for s in T); print(f"  enough minus {w}: {avg(T, T, 'enough') - avg(T, T, w):+.1f} ({B[125]:+.1f} to {B[9874]:+.1f}); less silence on {better} of {len(T)} seeds")
