"""Recounts this page from results/. Standard library only. Takes a few minutes."""
import gzip, json, random
from pathlib import Path
H = Path(__file__).resolve().parent / "results"
S = {}
with gzip.open(H / "scores.jsonl.gz", "rt") as f:
    for l in f:
        x = json.loads(l); S.setdefault((x["cfg"], x["traffic"], x["share"], x["setup"]), {})[str(x["seed"])] = (x["bad"], x["calls"])
PAIRS = (("r1-whole", "r0-whole"), ("r1-bar", "r0-bar"), ("adaptive", "r0-bar"))
rate = lambda r: 100 * sum(v[0] for v in r.values()) / sum(v[1] for v in r.values())
def diff(a, b, seed):
    ids = sorted(a); g = random.Random(seed); A = [(a[i][0], a[i][1], b[i][0], b[i][1]) for i in ids]; d = []
    for _ in range(10000):
        x, y, z, w = map(sum, zip(*g.choices(A, k=len(A)))); d.append(100 * (x / y - z / w))
    d.sort(); p = rate(a) - rate(b); lo, hi = d[50], d[9949]
    return p, lo, hi, "YES" if p <= -2 and hi < 0 else ("NO" if lo > -2 else "CAN'T TELL")
print("Main number: % of calls with a pause over 600 ms (3 workers, 1x voice)")
for t in ("steady", "near", "short", "long"):
    print(f"  {t:7s}", "  ".join(f"{s} {rate(S['base', t, 0.0, s]):.1f}" for s in ("r0-whole", "r1-whole", "r0-bar", "r1-bar", "adaptive", "drop", "none")))
print("\nThe 42 comparisons set in advance (short and long rush)")
verdicts = []
for cfg in sorted({k[0] for k in S}):
    for t in ("short", "long"):
        for a, b in PAIRS:
            p, lo, hi, v = diff(S[cfg, t, 0.0, a], S[cfg, t, 0.0, b], 16); verdicts.append(v)
            print(f"  {cfg:11s} {t:5s} {a} vs {b}: {p:+.1f} ({lo:+.1f} to {hi:+.1f}) {v}")
assert len(verdicts) == 42 and set(verdicts) == {"NO"}
print("all 42: NO")
for tag in ("shared0.25", "shared0.5", "shared1.0", "newshape_w4"):
    with gzip.open(H / f"rows_{tag}.json.gz", "rt") as f: R = json.load(f)
    print(f"\nAttack: {tag}")
    for t in ("steady", "near", "short", "long"):
        for a, b in PAIRS:
            p, lo, hi, v = diff(R[f"{t}|{a}"], R[f"{t}|{b}"], 23)
            print(f"  {t:6s} {a} vs {b}: {p:+.1f} ({lo:+.1f} to {hi:+.1f}) {v}")
