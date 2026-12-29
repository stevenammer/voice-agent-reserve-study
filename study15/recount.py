"""Counts study 15 again from test.json without the scorer or the simulator. Different resampling seed."""
import gzip, json, random, os
R = json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test.json.gz"), "rt"))
S = sorted({r["seed"] for r in R}); W = ("first", "two", "enough", "bar")
assert len(R) == 5 * 4 * 160 and len({(r["seed"], r["slow"], r["way"]) for r in R}) == len(R) and S == list(range(15000, 15160))
Q = {(r["slow"], r["way"], r["seed"]): (sum(r["quiet"]), len(r["quiet"])) for r in R}
def mean(v, w, seeds):
    a = b = 0
    for s in seeds: x, n = Q[v, w, s]; a += x; b += n
    return 1000 * a / b
g = random.Random(77); yes = {w: True for w in W[:3]}
for v in range(1, 6):
    draws = [g.choices(S, k=len(S)) for _ in range(4000)]; bar = [mean(v, "bar", d) for d in draws]; out = []
    for w in W[:3]:
        d = sorted(b - mean(v, w, x) for b, x in zip(bar, draws)); m = mean(v, "bar", S) - mean(v, w, S); lo, hi = d[12], d[3987]
        yes[w] &= hi < 0 if v >= 3 else m <= 20; out.append(f"{w} {m:+.0f} ({lo:+.0f} to {hi:+.0f})")
    print(f"{v}x:", {w: round(mean(v, w, S)) for w in W}, "| higher bar minus", ", ".join(out))
print("1:", "YES" if yes["first"] and yes["two"] else "NO", "| 2:", "YES" if yes["enough"] else "NO")
