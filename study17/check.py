"""Recounts this page from results/. Standard library only."""
import gzip, hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent
assert hashlib.sha256((H / "interp.py").read_bytes()).hexdigest() == (H / "interp.sha256").read_text().split()[0]
def load(name):
    out = {}
    with gzip.open(H / "results" / f"{name}.jsonl.gz", "rt") as f:
        for l in f:
            x = json.loads(l)
            says = [e for e in x["events"] if e[0] == "say"]
            wrong = sum(e[2] != x["gold"] for e in says) + sum(e[0] == "cut" and e[2] == x["gold"] for e in x["events"])
            lat = says[-1][1] - x["true_end"] if x["final"] == x["gold"] else None
            out[x["E"], x["slow"], x["arm"], x["pair"], x["end"], x["seed"]] = (lat, wrong)
    return out
for name in ("original", "must_finish_current", "must_finish_all_guesses"):
    M = load(name); print(f"\n== {name}: seconds to first useful word (and wrong lines per utterance)")
    for E in (0.3, 0.5, 0.8):
        for slow in (1, 3):
            mean = {}
            for arm in ("wait", "once", "keep"):
                v = [m for k, m in M.items() if k[:3] == (E, slow, arm)]; la = [a for a, _ in v if a is not None]
                mean[arm] = (sum(la) / len(la), sum(w for _, w in v) / len(v))
            print(f"  end={E} voice={slow}x ", "  ".join(f"{a} {t:.2f} ({w:.2f})" for a, (t, w) in mean.items()),
                  f"| keep minus once {mean['keep'][0] - mean['once'][0]:+.2f}, keep minus wait {mean['keep'][0] - mean['wait'][0]:+.2f}")
