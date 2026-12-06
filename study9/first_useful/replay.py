"""Scenario sweep over measured timings, with failures retained in each denominator."""
from pathlib import Path
from statistics import median
import json

DATA = Path(__file__).with_name("synthetic-timings.json")
DEADLINE_MS = 2000
LEADS_MS = (0, 4000, 6000, 8000, 12000)


def timing(work, lead, start, duration, *, valid=True):
    available = max(0, work - (lead if valid else 0))
    bridge_end = start + duration
    return max(available, bridge_end), max(0, available - bridge_end)


def replay(work, leads, start, duration):
    return [sum(timing(t, lead, start, duration)[0] <= DEADLINE_MS for t in work) for lead in leads]


def main():
    data = json.loads(DATA.read_text())
    actual = data["measured_acknowledgment_ms"]
    assert timing(7000, 5500, 500, 1000) == (1500, 0)
    assert timing(7000, 5000, 500, 1000) == (2000, 500)
    assert timing(7000, 6000, 500, 1000, valid=False) == timing(7000, 0, 500, 1000)
    assert timing(0, 0, 0, actual)[0] > DEADLINE_MS
    for model, row in data["models"].items():
        work, total = row["passing_ready_ms"], row["attempts"]
        gaps = [timing(t, 0, 0, actual)[1] for t in work]
        result = replay(work, LEADS_MS, 500, 1000)
        assert 0 <= len(work) <= total and result == sorted(result)
        print(model, "median gap ms =", median(gaps), "correct by 2s =", result, "/", total)


if __name__ == "__main__":
    main()
