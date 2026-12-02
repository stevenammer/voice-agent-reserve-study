"""Study 9 checks using out-of-registration seeds and synthetic receipts."""
import copy
from pathlib import Path
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run9


def test_standalone_simulator_matches_study7_and_preserves_needed_capacity():
    # A fresh process rules out another test installing the predictor as a side effect.
    subprocess.run([sys.executable, "-c", """
import sim9
from sim9 import sim7
import policies2
for policy in (policies2.top_k(9), policies2.first_sentence_only(.06)):
    episode = sim7.make_episode(9018, 10)
    baseline = sim7.simulate(episode, policy)
    r0 = sim9.simulate(episode, policy, reserve=0)
    r1 = sim9.simulate(episode, policy, reserve=1)
    for field in ("latencies", "dead_air", "first_gap", "rendered", "wasted", "zero_wait"):
        assert getattr(baseline, field) == getattr(r0, field), field
    assert r0.first_gap and len(r1.first_gap) == len(r0.first_gap)
    assert ("speculative", 0) in r0.render_starts
    assert ("speculative", 0) not in r1.render_starts
    assert ("needed", 0) in r1.render_starts
"""], cwd=HERE, check=True)


def fixture():
    gaps = {"whole-r0": 0.5, "whole-r1": 0.4, "first-r0": 0.25, "first-r1": 0.26}
    return {"kind": "n100-piper", "rows": [
        {"seed": seed, "arm": arm, "position": position,
         "lat": [0.8], "extra": [gaps[arm]], "dead": [0.1],
         "renders": [0.25, 0.5], "concurrency": [1, 3 if arm.endswith("0") else 2]}
        for seed, arm, position in run9.schedule()
    ]}


def test_balanced_schedule():
    rows = list(run9.schedule())
    assert len(rows) == 80 and len(set(rows)) == 80
    for arm in run9.ARMS:
        assert sum(r[1] == arm for r in rows) == 20
        assert all(sum(r[1:] == (arm, k) for r in rows) == 5 for k in range(4))


def test_realtime_loop_collects_complete_metrics_without_piper(monkeypatch):
    import rt9

    class Clock:
        now = 0.0

        def monotonic(self):
            return self.now

        def sleep(self, duration):
            self.now += duration

    class VirtualRenderQueue:
        def __init__(self, clock):
            self.clock = clock
            self.pending = []

        def put(self, job):
            key, _ = job
            duration = 0.12
            self.pending.append((self.clock.now + duration, key, 0.35, duration))

        def empty(self):
            return all(row[0] > self.clock.now for row in self.pending)

        def get(self, timeout=None):
            record = min(self.pending)
            self.pending.remove(record)
            end, key, audio, duration = record
            self.clock.now = max(end, self.clock.now)
            return key, end, audio, duration

    for reserve in (0, 1):
        clock = Clock()
        renders = VirtualRenderQueue(clock)
        monkeypatch.setattr(rt9, "time", clock)
        episode = rt9.sim7.make_episode(9019, run9.CALLS)
        result, durations, wall = rt9.run_episode(
            episode, rt9.P2.top_k(run9.K), [renders] * run9.WORKERS, renders, reserve=reserve,
        )
        assert len(result.latencies) == len(result.first_gap) == len(result.dead_air) > 0
        assert len(result.concurrency) == len(durations) > 0
        assert set(durations) == {0.12}
        assert wall > 0 and not renders.pending


def test_analyzer_separates_relative_and_absolute_gates():
    output = run9.analyze_hardware(fixture())
    assert all(output[key]["pass"] for key in ("H1", "H2", "H3"))
    assert output["H2"]["point"] == pytest.approx(-0.10)
    assert output["H3"]["point"] == pytest.approx(0.04)

    data = fixture()
    for row in data["rows"]:
        if row["arm"] == "first-r1":
            row["extra"] = [0.29]
            row["concurrency"] = [1, 3]
    output = run9.analyze_hardware(data)
    assert output["H1"]["by_policy"] == {"whole": True, "first": False}
    assert not output["H1"]["pass"] and not output["H3"]["pass"]


def test_analyzer_reports_undefined_relative_gate():
    data = fixture()
    for row in data["rows"]:
        if row["arm"] == "first-r0":
            row["extra"] = [0]
    analysis = run9.analyze_hardware(data)
    assert analysis["H3"]["pass"] is None
    assert "zero baseline" in analysis["H3"]["reason"]


def test_analyzer_rejects_unpaired_interrupted_and_simulated_receipts():
    for key in ("duplicate", "interrupted", "simulation", "partial-metrics"):
        data = copy.deepcopy(fixture())
        if key == "duplicate":
            data["rows"][-1] = data["rows"][0]
        elif key == "interrupted":
            data["interrupted"] = {"reason": "synthetic crash"}
        elif key == "simulation":
            data["kind"] = "simulation-solo-render-cost"
        else:
            data["rows"][0]["concurrency"].pop()
        with pytest.raises(ValueError):
            run9.analyze_hardware(data)
