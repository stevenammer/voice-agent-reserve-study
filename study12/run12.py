"""Study 12: a real voice that's slower than real time. Whole replies, first sentences, or just enough. Invented callers, public code."""
import hashlib, itertools, json, multiprocessing as mp, os, platform, statistics, subprocess, sys, time, urllib.request
NAME, SEEDS = "@@NAME@@", range(@@SEEDS@@); WORK = os.environ.get("S12_WORK", "/kaggle/working"); SRC = os.environ.get("S12_SRC", "/tmp/voice"); COMMIT = "1ddb630"; WORKERS = 3
URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/high/en_US-lessac-high.onnx"; MODEL = os.environ.get("S12_MODEL", "/tmp/en_US-lessac-high.onnx")
SHA = {"": "4cabf7c3a638017137f34a1516522032d4fe3f38228a843cc9b764ddcbcd9e09", ".json": "db42b97d9859f257bc1561b8ed980e7fb2398402050a74ddd6cbec931a92412f"}
WAYS = ("whole", "first", "enough"); ORDERS = list(itertools.permutations(WAYS)); sys.path.insert(0, SRC + "/study9")
def worker(i, o):
    import rt9; rt9.MODEL = MODEL; rt9.worker(i, o)
def opening(g, segs, bridge, cost):
    """Fewest sentences to have ready so the rest, made one after another from the end of the turn, always arrive in time."""
    r = [cost[g.text[s]] for s in segs]; p = [g.play[s] for s in segs]
    for m in range(1, len(segs)):
        if all(sum(r[m:j + 1]) <= bridge + sum(p[:j]) for j in range(m, len(segs))): return m
    return len(segs)
def main():
    if "S12_MODEL" not in os.environ:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "piper-tts==1.8.0", "onnxruntime==1.24.4"], check=True)
        subprocess.run(["git", "clone", "-q", "https://github.com/stevenammer/voice-agent-reserve-study", SRC], check=True); subprocess.run(["git", "-C", SRC, "checkout", "-q", COMMIT], check=True)
        for e in SHA: urllib.request.urlretrieve(URL + e, MODEL + e)
    for e, want in SHA.items(): assert hashlib.sha256(open(MODEL + e, "rb").read()).hexdigest() == want, "not the same voice file"
    import rt9, sim9, sim2, sim3, policies2 as P2
    for n in (1, 2): sim2.FAMILIES[f"C{n}"] = dict(sim2.FAMILIES["S3"], calls=n, workers=WORKERS)
    ctx = mp.get_context("spawn"); inq = [ctx.Queue() for _ in range(WORKERS)]; outq = ctx.Queue(); P = [ctx.Process(target=worker, args=(q, outq), daemon=True) for q in inq]; [p.start() for p in P]
    for _ in P: assert outq.get(timeout=300)[0] == "ready"
    texts = sorted(sim9.SOLO); cost, play = {}, {}  # time every sentence once with all three workers busy, before any caller
    if "S12_FEW" in os.environ: texts = sorted({t for s in SEEDS for t in rt9.sim7.make_episode(s, 1).graph.text.values()})
    for n, t in enumerate(texts): inq[n % WORKERS].put((t, t))
    for _ in texts: t, _, a, s = outq.get(timeout=600); cost[t], play[t] = s, a
    rate = statistics.median(cost[t] / play[t] for t in texts); calls = 2 if rate <= 1.8 else 1; cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    data = {"name": NAME, "cpu": cpu, "cores": len(os.sched_getaffinity(0)), "python": platform.python_version(), "commit": COMMIT, "rate": rate, "calls": calls, "cost": cost, "play": play, "rows": []}
    print(NAME, cpu, "seconds to make 1 s of speech, 3 at once:", round(rate, 2), "callers:", calls, flush=True); base = sim2._candidates; state = {}
    def cands(ep, c, ph, k, t, tp, ae, pending, *rest):
        out = base(ep, c, ph, k, t, tp, ae, pending, *rest)
        if state["way"] != "enough" or not out: return out
        g, turn, need = ep.graph, ep.calls[c][k if ph != "wait" else 0], {}
        for a, pa in enumerate(sim2.belief(g, turn, t - tp if ph == "caller" else 0.0, ep.fam)):
            segs = g.pieces[turn.state][a]
            if pa <= 1e-4 or not segs: continue
            if (turn.state, a) not in state["m"]: state["m"][turn.state, a] = opening(g, segs, g.bridge_play[a], cost)
            for s in segs[:state["m"][turn.state, a]]: need[s] = need.get(s, 0.0) + pa
        for key, f in out: f["need"] = need.get(key[2], 0.0)
        return out
    sim2._candidates = cands; pol = {"whole": P2.top_k(9), "first": P2.first_sentence_only(0.06), "enough": lambda f: f["need"] + 1e-6 * f["is_head"] if f["need"] > 0.06 else 0.0}
    for n, seed in enumerate(SEEDS):
        for pos, way in enumerate(ORDERS[n % 6]):
            ep = rt9.sim7.make_episode(seed, calls); g = ep.graph; g.play.update({s: play[g.text[s]] for s in g.text}); state.update(way=way, m={})
            load = os.getloadavg(); r, renders, wall = rt9.run_episode(ep, pol[way], inq, outq, reserve=0); sizes = [opening(g, s, g.bridge_play[a], cost) for row in g.pieces for a, s in enumerate(row) if s]
            data["rows"].append({"seed": seed, "way": way, "position": pos, "load": load, "quiet": r.dead_air, "first": r.first_gap, "lat": r.latencies, "work": sum(renders), "opening": statistics.mean(sizes), "wall_s": wall})
            json.dump(data, open(f"{WORK}/study12-{NAME}.json", "w")); print(seed, way, round(wall), "s, quiet", round(1000 * statistics.mean(r.dead_air)), flush=True)
    [q.put(None) for q in inq]; print("finished", flush=True)
if __name__ == "__main__": main()
