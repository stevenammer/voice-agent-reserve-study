"""Offline design validation, simulation, and the separately gated Study 9 hardware run."""
import argparse
from contextlib import contextmanager
import fcntl
import importlib.util
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import random
from statistics import mean, median
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ARMS = ("whole-r0", "whole-r1", "first-r0", "first-r1")
SEEDS = tuple(range(6100, 6120))
WORKERS = 3
CALLS = 10
K = 9
THETA = 0.06
BOOTSTRAPS = 2000
MODEL = (Path.home() / "organize/call-center-future-2026-10-19/voice-poc"
         / "models/piper/en_US-lessac-medium.onnx")
HARDWARE_OUTPUT = HERE / "results/real9.json"


def schedule():
    for i, seed in enumerate(SEEDS):
        rotated = ARMS[i % 4:] + ARMS[:i % 4]
        for position, arm in enumerate(rotated):
            yield seed, arm, position


def policy_for(arm, policies):
    return policies.top_k(K) if arm.startswith("whole") else policies.first_sentence_only(THETA)


def collect_rows(data):
    """Reject missing, repeated, or malformed episodes before evaluating any gate."""
    expected = set(schedule())
    rows = data["rows"]
    observed = [(r["seed"], r["arm"], r["position"]) for r in rows]
    if len(observed) != len(expected) or set(observed) != expected or "interrupted" in data:
        raise ValueError("incomplete or invalid four-arm schedule; no exclusions or replacement episodes")
    by_arm = {}
    for arm in ARMS:
        by_arm[arm] = sorted((r for r in rows if r["arm"] == arm), key=lambda r: r["seed"])
        for row in by_arm[arm]:
            for field in ("lat", "extra", "dead", "renders"):
                values = row[field]
                if not values or any(not math.isfinite(x) or x < 0 for x in values):
                    raise ValueError(f"invalid {field} for {row['seed']} {arm}")
            if len({len(row[k]) for k in ("lat", "extra", "dead")}) != 1:
                raise ValueError("turn metrics must have matching lengths")
            if len(row["concurrency"]) != len(row["renders"]) or not all(
                type(n) is int and 1 <= n <= WORKERS for n in row["concurrency"]
            ):
                raise ValueError("every render needs a valid worker count and duration")
    return by_arm


def percentile(values, q):
    return sorted(values)[int(q * (len(values) - 1))]


def paired_interval(before, after, *, relative):
    """Paired bootstrap over episode indices, pooling the selected turns."""
    before_sums = [sum(r["extra"]) for r in before]
    after_sums = [sum(r["extra"]) for r in after]
    before_turns = [len(r["extra"]) for r in before]
    after_turns = [len(r["extra"]) for r in after]
    def delta(idx):
        base = sum(before_sums[i] for i in idx) / sum(before_turns[i] for i in idx)
        difference = sum(after_sums[i] for i in idx) / sum(after_turns[i] for i in idx) - base
        if relative:
            return difference / base if base else None
        return difference

    n = len(before)
    rng = random.Random(9409)
    point = delta(range(n))
    draws = [delta([rng.randrange(n) for _ in range(n)]) for _ in range(BOOTSTRAPS)]
    if point is None or any(value is None for value in draws):
        return {"point": None, "ci95": None, "reason": "zero baseline wait in the estimate or a bootstrap sample"}
    draws.sort()
    return {"point": point, "ci95": [draws[50], draws[1949]]}


def analyze_hardware(data):
    if data.get("kind") != "n100-piper":
        raise ValueError("the empirical gates require the hardware receipt")
    rows = collect_rows(data)
    stats = {}
    for arm, episodes in rows.items():
        extra = [x for r in episodes for x in r["extra"]]
        latency = [x for r in episodes for x in r["lat"]]
        renders = [x for r in episodes for x in r["renders"]]
        concurrency = [x for r in episodes for x in r["concurrency"]]
        stats[arm] = {
            "turns": len(extra),
            "extra_mean_s": mean(extra),
            "latency_p95_s": percentile(latency, 0.95),
            "latency_p99_s": percentile(latency, 0.99),
            "dead_air_mean_s": mean(x for r in episodes for x in r["dead"]),
            "blowups": sum(mean(r["extra"]) > 0.5 for r in episodes),
            "render_s": sum(renders),
            "median_render_s": median(renders),
            "share_started_at_full_occupancy": concurrency.count(WORKERS) / len(concurrency),
        }
    h1_by_policy = {
        policy: stats[f"{policy}-r1"]["share_started_at_full_occupancy"]
        < stats[f"{policy}-r0"]["share_started_at_full_occupancy"]
        for policy in ("whole", "first")
    }
    h2 = paired_interval(rows["whole-r0"], rows["whole-r1"], relative=False)
    h3 = paired_interval(rows["first-r0"], rows["first-r1"], relative=True)
    h2["pass"] = h2["ci95"][1] < 0
    h3["pass"] = None if h3["ci95"] is None else h3["ci95"][1] < 0.10
    return {
        "kind": "n100-piper-analysis",
        "episodes_per_arm": len(SEEDS),
        "H1": {"pass": all(h1_by_policy.values()), "by_policy": h1_by_policy},
        "H2": {"unit": "seconds", **h2},
        "H3": {"unit": "relative change", **h3},
        "policies": stats,
    }


def simulate_cost():
    import sim9
    from sim9 import sim7
    import policies2

    gaps = {arm: [] for arm in ARMS}
    for seed, arm, _ in schedule():
        episode = sim7.make_episode(seed, CALLS)
        policy = policy_for(arm, policies2)
        result = sim9.simulate(episode, policy, reserve=int(arm[-1]))
        gaps[arm].extend(result.first_gap)
    means = {arm: mean(values) for arm, values in gaps.items()}
    return {
        "kind": "simulation-solo-render-cost",
        "seeds": list(SEEDS),
        "calls": CALLS,
        "arms": {arm: {"turns": len(gaps[arm]), "extra_mean_s": means[arm]} for arm in ARMS},
        "reservation_delta_s": {p: means[f"{p}-r1"] - means[f"{p}-r0"]
                                for p in ("whole", "first")},
    }


def preflight():
    blockers = []
    cpu = Path("/proc/cpuinfo").read_text()
    if "N100" not in cpu:
        blockers.append("CPU does not match the preregistered N100")
    if len(os.sched_getaffinity(0)) != 4:
        blockers.append("process does not have the N100's four cores available")
    for path in (MODEL, MODEL.with_suffix(".onnx.json")):
        if not path.is_file():
            blockers.append(f"missing {path.name}")
    for module in ("piper", "onnxruntime"):
        if importlib.util.find_spec(module) is None:
            blockers.append(f"{module} unavailable in this interpreter")
    load = os.getloadavg()
    if max(load[:2]) > 1:
        blockers.append("one- or five-minute load above 1 on the four-core test machine")
    if HARDWARE_OUTPUT.exists():
        blockers.append("hardware receipt exists; the preregistration allows one attempt")
    return {"ready": not blockers, "load": load, "blockers": blockers}


def save_receipt(path, data):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as out:
        json.dump(data, out, indent=2)
        out.write("\n")
        staged = Path(out.name)
        out.flush()
        os.fsync(out.fileno())
    staged.replace(path)


@contextmanager
def machine_lock():
    runtime = Path(os.environ.get("XDG_RUNTIME_DIR", Path.home() / ".cache"))
    runtime.mkdir(parents=True, exist_ok=True)
    with (runtime / "ccf-study9.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def run_hardware():
    import rt9

    with machine_lock():
        checks = preflight()
        if not checks["ready"]:
            raise SystemExit(json.dumps(checks, indent=2))
        git = lambda *args: subprocess.check_output(["git", "-C", HERE, *args], text=True).strip()
        if git("status", "--porcelain", "--untracked-files=no"):
            raise SystemExit("commit the experiment source before starting the hardware receipt")
        data = {"kind": "n100-piper", "commit": git("rev-parse", "HEAD"), "preflight": checks,
                "calls": CALLS, "workers": WORKERS, "top_k": K, "theta": THETA, "rows": []}
        HARDWARE_OUTPUT.parent.mkdir(exist_ok=True)
        # The exclusive receipt is created before any synthesis. Never resume or overwrite a run.
        with HARDWARE_OUTPUT.open("x") as output:
            json.dump(data, output)
        context = mp.get_context("spawn")
        inputs, output = [context.Queue() for _ in range(WORKERS)], context.Queue()
        workers = []
        active = None
        try:
            for inbox in inputs:
                process = context.Process(target=rt9.worker, args=(inbox, output), daemon=True)
                process.start()
                workers.append(process)
            for _ in workers:
                if output.get(timeout=60)[0] != "ready":
                    raise RuntimeError("worker did not report ready")
            for seed, arm, position in schedule():
                active = {"seed": seed, "arm": arm, "position": position, "load": os.getloadavg()}
                ep = rt9.sim7.make_episode(seed, CALLS)
                policy = policy_for(arm, rt9.P2)
                result, renders, wall = rt9.run_episode(ep, policy, inputs, output, reserve=int(arm[-1]))
                data["rows"].append({**active, "lat": result.latencies, "extra": result.first_gap,
                                     "dead": result.dead_air, "renders": renders,
                                     "concurrency": result.concurrency, "wall_s": wall})
                save_receipt(HARDWARE_OUTPUT, data)
                print(seed, arm, f"{wall:.1f}s", flush=True)
        except (Exception, KeyboardInterrupt) as exc:
            data["interrupted"] = {"episode": active, "error": f"{type(exc).__name__}: {exc}"}
            save_receipt(HARDWARE_OUTPUT, data)
            raise
        finally:
            for inbox in inputs:
                inbox.put(None)
            for process in workers:
                process.join(timeout=5)
                if process.is_alive():
                    process.terminate()
                    process.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--preflight", action="store_true")
    action.add_argument("--simulate", action="store_true")
    action.add_argument("--run-hardware", action="store_true")
    action.add_argument("--analyze", type=Path)
    args = parser.parse_args()
    if args.run_hardware:
        run_hardware()
        return
    if args.preflight:
        result = preflight()
    elif args.simulate:
        result = simulate_cost()
    else:
        result = analyze_hardware(json.loads(args.analyze.read_text()))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
