"""Compile Lean checks against the public browser and alignment receipt."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile

rows = json.loads(Path(__file__).with_name('receipt.json').read_text(), parse_float=Decimal)['cases']
valid = [row for row in rows if row['valid']]
assert valid
assert all(row['prior_permission'] == 200 and row['prior_response_delivered_late'] and row['completed'] for row in valid)

def ticks(value):
    value = value * 10
    assert value == int(value)
    return int(value)

proof = ["-- All latency numbers are in tenths of a millisecond."]
for column, wanted in (('old_plays',0),('old_retry',409)):
    got = ", ".join(str(row[column]) for row in valid)
    proof.append(f"example : ([{got}] : List Nat).all (· == {wanted}) = true := by decide")
paired = {(row['pair'],row['policy']):row for row in valid}
for pair in sorted({row['pair'] for row in valid}):
    baseline, variant = (paired.get((pair,k)) for k in ('control','candidate'))
    if not (baseline and variant):
        continue
    for ear in ('base.en','tiny.en'):
        a, b = (row['alignment'][ear] for row in (baseline, variant))
        for timing in (a,b):
            if timing['price_onset_ms'] is not None and timing['cashback_complete_ms'] is not None:
                proof.append(f"example : {ticks(timing['price_onset_ms'])} < ({ticks(timing['cashback_complete_ms'])} : Nat) := by decide")
        before, after = a['cashback_complete_ms'], b['cashback_complete_ms']
        if before is not None and after is not None:
            proof.append(f"example : {ticks(after)} < ({ticks(before)} : Nat) := by decide")

with tempfile.TemporaryDirectory() as directory:
    file = Path(directory) / 'Receipt.lean'
    file.write_text("\n".join(proof) + "\n")
    subprocess.run([sys.argv[1] if len(sys.argv) > 1 else 'lean', str(file)], check=True)
print(f"Lean checked {len(proof)-1} recorded statements")
