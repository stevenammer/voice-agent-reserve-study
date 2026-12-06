"""Independently check the report's timing and suppression arithmetic in Lean."""
from decimal import Decimal
from pathlib import Path
import json
import subprocess
import sys
import tempfile

data = json.loads(Path(__file__).with_name("receipt.json").read_text(), parse_float=Decimal)
rows = {row["case"]:row for row in data["cases"]}
assert len(rows) == 5
assert all(row["replacement_completed"] and row["permission_response_delivered_late"]
           and row["old_permission_status"] == 200 for row in rows.values())

def tenths_of_ms(value):
    scaled = value * 10
    assert int(scaled) == scaled and scaled >= 0
    return int(scaled)

proof = ["-- Units are tenths of a millisecond."]
for field, value in (("old_plays", 0), ("old_lease_retry", 409)):
    observed = ", ".join(str(row[field]) for row in rows.values())
    proof.append(f"example : ([{observed}] : List Nat).all (· == {value}) = true := by decide")

for suffix in ("billing", "refund"):
    using_answer = rows[f"{suffix}-fact"]["decoders"]
    with_lead = rows[f"{suffix}-control"]["decoders"]
    for name in ("base.en", "tiny.en"):
        direct, control = using_answer[name]["cue_start_ms"], with_lead[name]["cue_start_ms"]
        if direct is not None and control is not None:
            proof.append(f"example : {tenths_of_ms(direct)} < ({tenths_of_ms(control)} : Nat) := by decide")

for name in ("base.en", "tiny.en"):
    cue = rows["refund-amount"]["decoders"][name]["cue_start_ms"]
    proof.append(f"example : {tenths_of_ms(cue)} ≤ (20000 : Nat) := by decide")
    complete = rows["refund-amount"]["decoders"][name]["cashback_complete_ms"]
    proof.append(f"example : (80000 : Nat) < {tenths_of_ms(complete)} := by decide")

with tempfile.TemporaryDirectory() as directory:
    file = Path(directory) / 'Receipt.lean'
    file.write_text("\n".join(proof) + "\n")
    subprocess.run([sys.argv[1] if len(sys.argv) > 1 else 'lean', str(file)], check=True)
print(f"Lean verified {len(proof)-1} receipt statements")
