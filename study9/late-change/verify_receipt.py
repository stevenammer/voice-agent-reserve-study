"""Generate the Lean evidence from the public receipt and check it with Lean."""
import argparse
import json
import subprocess
import tempfile
from decimal import Decimal
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--lean", default="lean")
args = parser.parse_args()
receipt = json.loads(Path(__file__).with_name("receipt.json").read_text(), parse_float=Decimal)
cases = receipt["cases"]


def tenths_of_ms(value):
    scaled = value * 10
    if scaled != int(scaled) or scaled < 0:
        raise ValueError("Expected a nonnegative time with at most one decimal place")
    return int(scaled)


assert len(cases) == 7
assert all(row["replacement_completed"] for row in cases)
late = [row for row in cases if row["condition"] == "authorization response delivered late"]
assert len(late) == 1
assert late[0]["released_old_response"]
assert late[0]["original_authorization_status"] == 200

proof = [
    "-- Time is expressed in tenths of a millisecond.",
    "example : ([" + ", ".join(str(row["old_browser_plays"]) for row in cases)
    + "] : List Nat).all (· == 0) = true := by decide",
    "example : ([" + ", ".join(str(row["old_lease_retry_status"]) for row in cases)
    + "] : List Nat).all (· == 409) = true := by decide",
]
for direction in ("price to cancellation", "cancellation to price"):
    by_policy = {row["condition"]: row for row in cases if row["case"] == direction}
    assembled = by_policy["assembled recovery"]
    live = by_policy["live recovery"]
    exact = by_policy["exact recovery cache"]
    assert assembled["audio_source"] == "assembled" and assembled["exact_cache"] == "miss"
    assert live["audio_source"] == "live" and exact["audio_source"] == "cache"
    playback = tenths_of_ms(assembled["replacement_playback_ms"])
    live_playback = tenths_of_ms(live["replacement_playback_ms"])
    proof.extend([
        f"example : {playback} ≤ (3000 : Nat) := by decide",
        f"example : {playback} + 49000 < ({live_playback} : Nat) := by decide",
    ])
    for decoder, measurement in assembled["decoders"].items():
        cue = measurement["cue_start_ms"]
        if cue is None:
            assert direction == "price to cancellation" and decoder == "tiny.en"
            continue
        cue_start = tenths_of_ms(cue)
        cue_end = tenths_of_ms(measurement["cue_complete_ms"])
        proof.append(f"example : 20000 < ({cue_start} : Nat) ∧ {cue_start} ≤ {cue_end} := by decide")

with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / "LateChangeReceipt.lean"
    source.write_text("\n".join(proof) + "\n")
    subprocess.run([args.lean, str(source)], check=True)
print(f"Lean checked {len(proof) - 1} receipt statements")
