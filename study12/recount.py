"""Second count of study 12, written apart from score12.py. Run: python3 recount.py a.json b.json"""
import json, sys, random
from collections import defaultdict
def pct(v, p):
    v = sorted(v); return v[min(len(v)-1, int(p*len(v)))]
allseeds = []
for f in sys.argv[1:]:
    d = json.load(open(f)); t = defaultdict(dict)
    for x in d["rows"]:
        assert len(x["quiet"]) == len(x["first"]) == len(x["lat"]); assert all(q + 1e-9 >= g for q, g in zip(x["quiet"], x["first"]))
        t[x["seed"]][x["way"]] = x
    assert len(t) == 60 and all(set(v) == {"whole", "first", "enough"} for v in t.values())
    assert all(len({len(v[w]["quiet"]) for w in v}) == 1 for v in t.values()), "replies differ across ways"
    print("\n" + d["name"], "speed %.2f" % d["rate"], "callers", d["calls"], "replies per way", sum(len(v["first"]["quiet"]) for v in t.values()))
    for w in ("whole", "first", "enough"):
        q = [a for v in t.values() for a in v[w]["quiet"]]; g = [a for v in t.values() for a in v[w]["first"]]
        print("  %-6s silence %.0f  before start %.0f  inside %.0f  slowest 5%% of replies from %.0f ms  replies with no silence %.0f%%" % (w, 1e3*sum(q)/len(q), 1e3*sum(g)/len(g), 1e3*(sum(q)-sum(g))/len(q), 1e3*pct(q, .95), 100*sum(a < .001 for a in q)/len(q)))
    for w in ("first", "whole"):
        e = [1e3*(sum(v["enough"]["quiet"]) - sum(v[w]["quiet"]))/len(v[w]["quiet"]) for v in t.values()]
        print("  against %-5s: seeds lower %d, same %d, higher %d, middle seed %.0f ms" % (w, sum(a < -1 for a in e), sum(abs(a) <= 1 for a in e), sum(a > 1 for a in e), pct(e, .5)))
    allseeds.append(list(t.values()))
rng = random.Random(99)
def gap(S, w):
    n = sum(len(v[w]["quiet"]) for v in S); return 1e3*(sum(sum(v["enough"]["quiet"]) for v in S) - sum(sum(v[w]["quiet"]) for v in S))/n
print("\nBoth machines")
for w in ("first", "whole"):
    b = [gap([m[rng.randrange(60)] for m in allseeds for _ in range(60)], w) for _ in range(4000)]
    print("  just enough minus %-5s %+.0f (%+.0f to %+.0f)" % (w, gap([v for m in allseeds for v in m], w), pct(b, .025), pct(b, .975)))
    S = [v for m in allseeds for v in m]; drop = [gap(S[:i]+S[i+1:], w) for i in range(120)]; print("    leaving out any one seed: %+.0f to %+.0f" % (min(drop), max(drop)))
