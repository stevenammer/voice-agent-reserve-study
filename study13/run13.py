"""Study 13: study 10 again on a machine that is actually busy. Real Piper, invented callers, public code."""
import hashlib, json, multiprocessing as mp, os, platform, subprocess, sys, time, urllib.request
SEEDS = range(@@SEEDS@@); NAME = "@@NAME@@"; WORKERS, K, THETA = 3, 9, 0.06
LADDER = [int(x) for x in os.environ.get("S13_LADDER", "12,14,16,18,20,22,24,27,30").split(",")]; PRACTICE = [int(x) for x in os.environ.get("S13_PRACTICE", "14900,14901,14902").split(",")]; BUSY = 0.030
WORK = os.environ.get("S13_WORK", "/kaggle/working"); SRC = os.environ.get("S13_SRC", "/tmp/voice"); COMMIT = "1ddb630"
URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx"
SHA = {"": "5efe09e69902187827af646e1a6e9d269dee769f9877d17b16b1b46eeaaf019f", ".json": "efe19c417bed055f2d69908248c6ba650fa135bc868b0e6abb3da181dab690a0"}
MODEL = os.environ.get("S13_MODEL", "/tmp/en_US-lessac-medium.onnx")
sys.path.insert(0, SRC + "/study9")
def worker(i, o):
    import rt9; rt9.MODEL = MODEL; rt9.worker(i, o)
def main():
    if "S13_MODEL" not in os.environ:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "piper-tts==1.8.0", "onnxruntime==1.24.4"], check=True)
        subprocess.run(["git", "clone", "-q", "https://github.com/stevenammer/voice-agent-reserve-study", SRC], check=True); subprocess.run(["git", "-C", SRC, "checkout", "-q", COMMIT], check=True)
        for end in SHA: urllib.request.urlretrieve(URL + end, MODEL + end)
    for end, want in SHA.items(): assert hashlib.sha256(open(MODEL + end, "rb").read()).hexdigest() == want, "not the same voice file"
    import rt9, importlib.metadata as md; S = rt9.sim2; play, content, t0 = S.playback, [], time.monotonic()
    for c in LADDER: S.FAMILIES[f"C{c}"] = dict(S.FAMILIES["S3"], calls=c, workers=3)  # study 3 only registered up to 14 callers; same settings, more callers
    def noted(g, end, act, segs, ready): content.append(bool(segs)); return play(g, end, act, segs, ready)  # one mark per reply, same order as the times
    S.playback = noted
    cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    data = {"name": NAME, "cpu": cpu, "cores": len(os.sched_getaffinity(0)), "python": platform.python_version(), "versions": {p: md.version(p) for p in ("piper-tts", "onnxruntime", "numpy")}, "commit": COMMIT, "rows": []}
    print({k: v for k, v in data.items() if k != "rows"}, flush=True); ctx = mp.get_context("spawn"); inq = [ctx.Queue() for _ in range(WORKERS)]; outq = ctx.Queue()
    P = [ctx.Process(target=worker, args=(q, outq), daemon=True) for q in inq]; [p.start() for p in P]
    for _ in P: assert outq.get(timeout=180)[0] == "ready"
    # how many callers? the fewest that make whole replies wait 30 ms extra on practice seeds. first-sentence is never run here.
    data["ladder"] = []
    for calls in LADDER:
        ex = []
        for seed in PRACTICE: ex += rt9.run_episode(rt9.sim7.make_episode(seed, calls), rt9.P2.top_k(K), inq, outq, reserve=0)[0].first_gap
        m = sum(ex) / len(ex); data["ladder"].append([calls, m]); print("callers", calls, "average extra wait", round(1000 * m), "ms", flush=True)
        if m >= BUSY: break
    data["calls"] = calls
    for n, seed in enumerate(SEEDS):
        if time.monotonic() - t0 > 10.5 * 3600: print("time limit, stopping before seed", seed, flush=True); break
        for pos, arm in enumerate(("whole", "first") if n % 2 == 0 else ("first", "whole")):
            ep = rt9.sim7.make_episode(seed, calls); policy = rt9.P2.top_k(K) if arm == "whole" else rt9.P2.first_sentence_only(THETA)
            load = os.getloadavg(); content.clear(); r, renders, wall = rt9.run_episode(ep, policy, inq, outq, reserve=0); assert len(content) == len(r.latencies)
            data["rows"].append({"seed": seed, "arm": arm, "position": pos, "load": load, "lat": r.latencies, "extra": r.first_gap, "content": list(content), "dead": r.dead_air, "renders": renders, "concurrency": r.concurrency, "wall_s": wall})
            json.dump(data, open(f"{WORK}/study13-{NAME}.json", "w")); print(seed, arm, round(wall), "s", flush=True)
    for q in inq: q.put(None)
    print("finished", flush=True)
if __name__ == "__main__": main()
