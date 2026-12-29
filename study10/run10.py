"""Study 10: first sentence early vs whole reply early, 95th percentile chosen in advance. Real Piper, invented callers, public code."""
import hashlib, json, multiprocessing as mp, os, platform, subprocess, sys, time, urllib.request
SEEDS = range(@@SEEDS@@); NAME = "@@NAME@@"; CALLS, WORKERS, K, THETA = 10, 3, 9, 0.06
WORK = os.environ.get("S10_WORK", "/kaggle/working"); SRC = os.environ.get("S10_SRC", "/tmp/voice"); COMMIT = "1ddb630"
URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx"
SHA = {"": "5efe09e69902187827af646e1a6e9d269dee769f9877d17b16b1b46eeaaf019f", ".json": "efe19c417bed055f2d69908248c6ba650fa135bc868b0e6abb3da181dab690a0"}
MODEL = os.environ.get("S10_MODEL", "/tmp/en_US-lessac-medium.onnx")
sys.path.insert(0, SRC + "/study9")
def worker(i, o):
    import rt9; rt9.MODEL = MODEL; rt9.worker(i, o)
def main():
    if "S10_MODEL" not in os.environ:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "piper-tts==1.8.0", "onnxruntime==1.24.4"], check=True)
        subprocess.run(["git", "clone", "-q", "https://github.com/stevenammer/voice-agent-reserve-study", SRC], check=True); subprocess.run(["git", "-C", SRC, "checkout", "-q", COMMIT], check=True)
        for end in SHA: urllib.request.urlretrieve(URL + end, MODEL + end)
    for end, want in SHA.items(): assert hashlib.sha256(open(MODEL + end, "rb").read()).hexdigest() == want, "not the same voice file"
    import rt9, importlib.metadata as md
    cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    data = {"name": NAME, "cpu": cpu, "cores": len(os.sched_getaffinity(0)), "python": platform.python_version(), "versions": {p: md.version(p) for p in ("piper-tts", "onnxruntime", "numpy")}, "commit": COMMIT, "rows": []}
    print({k: v for k, v in data.items() if k != "rows"}, flush=True); ctx = mp.get_context("spawn"); inq = [ctx.Queue() for _ in range(WORKERS)]; outq = ctx.Queue()
    P = [ctx.Process(target=worker, args=(q, outq), daemon=True) for q in inq]; [p.start() for p in P]
    for _ in P: assert outq.get(timeout=180)[0] == "ready"
    for n, seed in enumerate(SEEDS):
        for pos, arm in enumerate(("whole", "first") if n % 2 == 0 else ("first", "whole")):
            ep = rt9.sim7.make_episode(seed, int(os.environ.get("S10_CALLS", CALLS))); policy = rt9.P2.top_k(K) if arm == "whole" else rt9.P2.first_sentence_only(THETA)
            load = os.getloadavg(); r, renders, wall = rt9.run_episode(ep, policy, inq, outq, reserve=0)
            data["rows"].append({"seed": seed, "arm": arm, "position": pos, "load": load, "lat": r.latencies, "extra": r.first_gap, "dead": r.dead_air, "renders": renders, "concurrency": r.concurrency, "wall_s": wall})
            json.dump(data, open(f"{WORK}/study10-{NAME}.json", "w")); print(seed, arm, round(wall), "s", flush=True)
    for q in inq: q.put(None)
    print("finished", flush=True)
if __name__ == "__main__": main()
