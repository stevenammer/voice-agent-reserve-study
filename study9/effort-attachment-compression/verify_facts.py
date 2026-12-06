"""Check the governing record for these fixtures without using model output."""
import csv
import io
import json
import re
import sys
from pathlib import Path


def governing_fact(rows):
    current = [row for row in rows if row.get("record") == "current"]
    if len(current) != 1:
        raise ValueError("Expected one current record")
    row = current[0]
    record = row.get("id")
    if not isinstance(record, str) or not re.fullmatch(r"R[0-9]{2}", record):
        raise ValueError("Malformed record ID")
    if row.get("approval") in ("approved", "denied") and not row.get("total"):
        return record, "approval", row["approval"]
    found = re.fullmatch(r"([0-9]+) dollars", row.get("total") or "")
    if found and not row.get("approval"):
        return record, "total", int(found.group(1))
    raise ValueError("Missing or ambiguous governing value")


def from_compressed(value):
    # Headroom 0.45 quotes the table as a JSON string.
    table = json.loads(value)
    header, text = table.split("\n", 1)
    shape = re.fullmatch(r"\[([0-9]+)\]\{([^}]+)\}", header)
    if not shape:
        raise ValueError("Expected a compressed table")
    fields = [field.split(":", 1)[0] for field in shape.group(2).split(",")]
    if len(fields) != len(set(fields)):
        raise ValueError("Duplicated field")
    lines = list(csv.reader(io.StringIO(text)))
    if len(lines) != int(shape.group(1)) or any(len(line) != len(fields) for line in lines):
        raise ValueError("Table shape mismatch")
    return [dict(zip(fields, line)) for line in lines]


def verify(raw, compressed):
    original = governing_fact(json.loads(raw))
    transformed = governing_fact(from_compressed(compressed))
    if original != transformed:
        raise ValueError("Governing fact changed")
    return original


def checked_reply(fact, *, budget):
    record, field, value = fact
    if field == "approval":
        can_act = value == "approved"
    else:
        if type(budget) is not int or budget < 0:
            raise ValueError("Missing or invalid budget")
        can_act = value <= budget
    return f"{'DO' if can_act else 'HOLD'} {record}"


if __name__ == "__main__":
    base = Path(sys.argv[1])
    fixtures = json.loads((base / "fixtures.json").read_text())
    compressed = dict(json.loads((base / "oracle-independent-receipt.json").read_text()))
    for case, _, raw, expected, _ in fixtures:
        fact = verify(raw, compressed[case])
        # Budget is the separately supplied, checked fixture input.
        decision = checked_reply(fact, budget=80)
        assert decision == expected, (case, decision, expected)
        print(case, *fact, decision)

    raw = next(row[2] for row in fixtures if row[0] == "approval_denied")
    original = compressed["approval_denied"]
    for old, replacement in (
        ("R12,current,,denied", "R12,current,,approved"),
        ("R12,current,,denied", "R12,earlier,,denied"),
        ("R12,current,,denied", "R17,current,,denied"),
        ("R13,routine,closed,", "R13,current,closed,denied"),
    ):
        altered = original.replace(old, replacement)
        assert altered != original
        try:
            verify(raw, altered)
        except ValueError:
            continue
        raise AssertionError(f"Mutation survived: {replacement}")
    print("Rejected four compressed-source mutations")
