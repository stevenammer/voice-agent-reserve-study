"""score14.py FILE... : scores study 14 by PREREGISTRATION.md."""
import json, random, sys
from statistics import mean
PLAN = {"machine-a": (range(14300, 14360), False), "machine-b": (range(14400, 14460), False), "machine-c": (range(14500, 14560), True), "machine-d": (range(14600, 14660), True)}
W = ("first", "two", "enough"); G = {False: [], True: []}
def ms(S, w, f="quiet"): return 1000 * sum(sum(s[w][f]) for s in S) / sum(len(s[w][f]) for s in S)
def diff(groups, w):
    r = random.Random(1414)  # fresh each time, so a left-out machine can't move a pooled range
    d = lambda g: ms(g, "enough") - ms(g, w); b = sorted(d([r.choice(x) for x in groups for _ in x]) for _ in range(10000)); return d([s for x in groups for s in x]), b[125], b[9874]
def word(d): return "YES" if d[2] < 0 else "NO, it loses" if d[1] > 0 else "CLOSE ENOUGH TO TIE" if d[1] >= -25 and d[2] <= 25 else "CAN'T TELL"
M = [json.load(open(f)) for f in sys.argv[1:]]; assert len({d["name"] for d in M}) == len(M) and all(d["name"] in PLAN for d in M)
print("missing machines:", sorted(set(PLAN) - {d["name"] for d in M}) or "none")
for d in sorted(M, key=lambda d: d["name"]):
    seeds, slow = PLAN[d["name"]]; by = {}; assert d["slow"] == slow and d["calls"] == 1
    for x in d["rows"]: assert x["seed"] in seeds and x["way"] in W and x["way"] not in by.setdefault(x["seed"], {}); by[x["seed"]][x["way"]] = x
    S = [by[s] for s in sorted(by) if len(by[s]) == 3]; assert all(len({len(s[w]["quiet"]) for w in W}) == 1 for s in S)
    use = len(S) >= 40 and (d["rate"] >= 1.8) == slow
    print(f"{d['name']}: {d['cpu']}, speech on processors {d['speech_cores']}, {d['rate']:.2f} s to make 1 s of speech, {len(S)} of 60 seeds{'' if use else ', LEFT OUT'}")
    if S:
        for w in W: q = sorted(x for s in S for x in s[w]["quiet"]); print(f"  {w:6} silence {ms(S, w):.0f}, before any speech beyond the opening clip {ms(S, w, 'first'):.0f}, inside {ms(S, w) - ms(S, w, 'first'):.0f}, slowest 5% from {1000 * q[int(.95 * len(q))]:.0f}, speech made {sum(s[w]['work'] for s in S):.0f} s")
        print("  just enough minus two %+.0f (%+.0f to %+.0f)," % diff([S], "two"), "minus first %+.0f (%+.0f to %+.0f)," % diff([S], "first"), "sentences called for", round(mean(s["enough"]["opening"] for s in S), 2))
    if use: G[slow].append(S)
V = {}
for slow, n in ((False, "Plain speed"), (True, "Slowed")):
    if not G[slow]: print(f"\n{n}: nothing to score"); continue
    a, b = diff(G[slow], "two"), diff(G[slow], "first"); V[slow] = word(a)
    print(f"\n{n}, {sum(map(len, G[slow]))} seeds, {len(G[slow])} machine(s)\n  Main: just enough minus always two %+.0f (%+.0f to %+.0f)" % a, V[slow], "\n  Second: just enough minus first %+.0f (%+.0f to %+.0f)" % b, word(b))
y = [n for s, n in ((False, "plain speed"), (True, "slowed")) if V.get(s) == "YES"]
if len(V) < 2: print("\nAdvice: none from the two-speed rule,", "no speed was tested" if not V else "only one speed was tested")
else: print("\nAdvice:", "use just enough" if len(y) == 2 else f"just enough only at {y[0]}" if y else "always two, it's simpler")
