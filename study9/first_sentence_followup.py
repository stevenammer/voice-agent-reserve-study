"""Exploratory paired analysis of first-sentence latency in the Study 9 receipt."""

import json
import random

from run9 import HARDWARE_OUTPUT, collect_rows, percentile


def bridge_timing(work_s, lead_s, bridge_start_s, bridge_duration_s):
    """Seconds after caller stop, assuming only valid work can start early."""
    ready_s = max(0, work_s - lead_s)
    bridge_end_s = bridge_start_s + bridge_duration_s
    return {
        "answer_ready_s": ready_s,
        "answer_audible_s": max(bridge_end_s, ready_s),
        "silence_after_bridge_s": max(0, ready_s - bridge_end_s),
    }


def analyze(receipt):
    if receipt.get("kind") != "n100-piper":
        raise ValueError("expected a Study 9 hardware receipt")
    rows = collect_rows(receipt)
    results = {}
    for reserve in (0, 1):
        whole = [row["lat"] for row in rows[f"whole-r{reserve}"]]
        first = [row["lat"] for row in rows[f"first-r{reserve}"]]
        indices = range(len(whole))

        def pooled_p95(episodes, sample):
            return percentile([lat for i in sample for lat in episodes[i]], 0.95)

        def delta_ms(sample):
            return 1000 * (pooled_p95(first, sample) - pooled_p95(whole, sample))

        rng = random.Random(9410)
        bootstrap = sorted(delta_ms(rng.choices(indices, k=len(indices))) for _ in range(2000))
        leave_one_out = [delta_ms([i for i in indices if i != omitted]) for omitted in indices]
        results[f"R({reserve})"] = {
            "seed_pairs": len(indices),
            "whole_turns": sum(map(len, whole)),
            "first_turns": sum(map(len, first)),
            "whole_p95_ms": 1000 * pooled_p95(whole, indices),
            "first_p95_ms": 1000 * pooled_p95(first, indices),
            "delta_ms": delta_ms(indices),
            "bootstrap_95_ms": [bootstrap[50], bootstrap[1949]],
            "leave_one_out_range_ms": [min(leave_one_out), max(leave_one_out)],
            "seeds_with_lower_p95": sum(delta_ms([i]) < 0 for i in indices),
        }
    return results


if __name__ == "__main__":
    receipt = json.loads(HARDWARE_OUTPUT.read_text())
    print(json.dumps({
        "hardware_reanalysis": analyze(receipt),
        "illustrative_seven_second_path": {
            f"{lead:g}s_lead": bridge_timing(7, lead, 0.5, 1)
            for lead in (0, 2, 4, 5, 5.5, 6)
        },
    }, indent=2))
