"""Study 14: a slower real voice. First sentence, always two, or just enough. Invented callers, public code."""
import hashlib, itertools, json, multiprocessing as mp, os, platform, statistics, subprocess, sys, time, urllib.request
NAME, SEEDS, SLOW = "machine-b", range(14400, 14460), False; WORK = os.environ.get("S14_WORK", "/kaggle/working"); SRC = os.environ.get("S14_SRC", "/tmp/voice"); COMMIT = "1ddb630"; WORKERS = 3
URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/high/en_US-lessac-high.onnx"; MODEL = os.environ.get("S14_MODEL", "/tmp/en_US-lessac-high.onnx")
SHA = {"": "4cabf7c3a638017137f34a1516522032d4fe3f38228a843cc9b764ddcbcd9e09", ".json": "db42b97d9859f257bc1561b8ed980e7fb2398402050a74ddd6cbec931a92412f"}
CUT = {"first": 0.2, "two": 0.3, "enough": 0.2} if SLOW else {"first": 0.03, "two": 0.06, "enough": 0.06}  # tuned in the simulator, size14.py
WAYS = ("first", "two", "enough"); ORDERS = list(itertools.permutations(WAYS)); sys.path.insert(0, SRC + "/study9")
def one_core():
    """One processor core: both of its halves if this machine lets us use both."""
    ok = os.sched_getaffinity(0); best = [min(ok)]
    for c in sorted(ok, reverse=True):
        t = open(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list").read().strip(); a = [int(x) for x in t.replace("-", ",").split(",")]
        sib = sorted(set(range(a[0], a[1] + 1) if "-" in t else a) & ok)
        if len(sib) > 1: best = sib
    return best
class Watched:
    """The same queue, but a slow sentence gets ten minutes, and a dead speech worker stops the run at once."""
    def __init__(self, q, P): self.q, self.P = q, P
    def alive(self):
        if not all(p.is_alive() for p in self.P): raise RuntimeError("a speech worker died")
    def empty(self): self.alive(); return self.q.empty()
    def get(self, timeout=None): self.alive(); return self.q.get(timeout=600)
def worker(i, o, cores):
    os.sched_setaffinity(0, cores); o.put(("cores", sorted(os.sched_getaffinity(0))))
    import rt9; rt9.MODEL = MODEL; rt9.worker(i, o)
def opening(g, segs, bridge, cost):
    """Fewest sentences to have ready so the rest, made one after another from the end of the turn, always arrive in time."""
    r = [cost[g.text[s]] for s in segs]; p = [g.play[s] for s in segs]
    for m in range(1, len(segs)):
        if all(sum(r[m:j + 1]) <= bridge + sum(p[:j]) for j in range(m, len(segs))): return m
    return len(segs)
def main():
    if "S14_MODEL" not in os.environ:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "piper-tts==1.8.0", "onnxruntime==1.24.4"], check=True)
        subprocess.run(["git", "clone", "-q", "https://github.com/stevenammer/voice-agent-reserve-study", SRC], check=True); subprocess.run(["git", "-C", SRC, "checkout", "-q", COMMIT], check=True)
        for e in SHA: urllib.request.urlretrieve(URL + e, MODEL + e)
    for e, want in SHA.items(): assert hashlib.sha256(open(MODEL + e, "rb").read()).hexdigest() == want, "not the same voice file"
    import rt9, sim9, sim2, sim3, policies2 as P2
    sim2.FAMILIES["C1"] = dict(sim2.FAMILIES["S3"], calls=1, workers=WORKERS); began = time.monotonic()
    ctx = mp.get_context("spawn"); inq = [ctx.Queue() for _ in range(WORKERS)]; outq = ctx.Queue(); every = sorted(os.sched_getaffinity(0)); cores = one_core() if SLOW else every
    P = [ctx.Process(target=worker, args=(q, outq, cores), daemon=True) for q in inq]; [p.start() for p in P]; seen = []
    if SLOW and set(every) - set(cores): os.sched_setaffinity(0, set(every) - set(cores))  # the caller script stays off the speech core
    for _ in range(2 * WORKERS):
        m = outq.get(timeout=300)
        if m[0] == "cores": seen.append(m[1])
    if seen != [cores] * WORKERS: raise RuntimeError(f"speech workers are on {seen}, not {cores}")
    texts = sorted(sim9.SOLO); cost, play = {}, {}  # time every sentence once with all three workers busy the whole time, before any caller
    if "S14_FEW" in os.environ: texts = sorted({t for s in SEEDS for t in rt9.sim7.make_episode(s, 1).graph.text.values()})
    left = list(texts)
    for w in range(WORKERS): inq[w].put(((w, left[0]), left.pop(0)))
    while len(cost) < len(texts):
        (w, t), _, a, x = outq.get(timeout=600)
        if t is not None: cost[t], play[t] = x, a
        if left: inq[w].put(((w, left[0]), left.pop(0)))
        elif len(cost) < len(texts): inq[w].put(((w, None), texts[0]))  # filler, so the last ones aren't timed on a quieter machine
    for _ in range(WORKERS - 1): outq.get(timeout=600)
    rate = statistics.median(cost[t] / play[t] for t in texts); calls = 1; cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    data = {"name": NAME, "cpu": cpu, "cores": len(every), "python": platform.python_version(), "commit": COMMIT, "slow": SLOW, "speech_cores": cores, "caller_cores": sorted(os.sched_getaffinity(0)), "cut": CUT, "rate": rate, "calls": calls, "cost": cost, "play": play, "rows": []}
    print(NAME, cpu, "seconds to make 1 s of speech, 3 at once:", round(rate, 2), "callers:", calls, flush=True); base = sim2._candidates; state = {}
    def cands(ep, c, ph, k, t, tp, ae, pending, *rest):
        out = base(ep, c, ph, k, t, tp, ae, pending, *rest)
        for key, f in out: f["two"] = float(key[2][0] in "hr")
        if state["way"] != "enough" or not out: return out
        g, turn, need = ep.graph, ep.calls[c][k if ph != "wait" else 0], {}
        for a, pa in enumerate(sim2.belief(g, turn, t - tp if ph == "caller" else 0.0, ep.fam)):
            segs = g.pieces[turn.state][a]
            if pa <= 1e-4 or not segs: continue
            if (turn.state, a) not in state["m"]: state["m"][turn.state, a] = opening(g, segs, g.bridge_play[a], cost)
            for s in segs[:state["m"][turn.state, a]]: need[s] = need.get(s, 0.0) + pa
        for key, f in out: f["need"] = need.get(key[2], 0.0)
        return out
    sim2._candidates = cands; pol = {"first": P2.first_sentence_only(CUT["first"]), "two": lambda f: f["p"] * f["two"] - CUT["two"] + 1e-6 * f["is_head"], "enough": lambda f: f["need"] + 1e-6 * f["is_head"] if f["need"] > CUT["enough"] else 0.0}
    for n, seed in enumerate(SEEDS):
        if time.monotonic() - began > 10.5 * 3600: print("out of time before seed", seed, flush=True); break
        for pos, way in enumerate(ORDERS[n % 6]):
            ep = rt9.sim7.make_episode(seed, calls); g = ep.graph; g.play.update({s: play[g.text[s]] for s in g.text}); state.update(way=way, m={})
            load = os.getloadavg(); r, renders, wall = rt9.run_episode(ep, pol[way], inq, Watched(outq, P), reserve=0); sizes = [opening(g, s, g.bridge_play[a], cost) for row in g.pieces for a, s in enumerate(row) if s]
            data["rows"].append({"seed": seed, "way": way, "position": pos, "load": load, "quiet": r.dead_air, "first": r.first_gap, "lat": r.latencies, "work": sum(renders), "opening": statistics.mean(sizes), "wall_s": wall})
            out = f"{WORK}/study14-{NAME}.json"; f = open(out + ".part", "w"); json.dump(data, f); f.close(); os.replace(out + ".part", out); print(seed, way, round(wall), "s, quiet", round(1000 * statistics.mean(r.dead_air)), flush=True)
    [q.put(None) for q in inq]; print("finished", flush=True)
if __name__ == "__main__": main()
