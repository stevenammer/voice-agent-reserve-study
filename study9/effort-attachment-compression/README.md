# Faster attachments can still lead to a wrong decision

Headroom on Oracle cut median prompt size from 486 to 379 tokens on a laptop Qwen model. The governing facts survived in all four cases. Even with a constrained reply format, both paths said to act after a denial and to spend more than the budget.

| Reply mode | Exact answers, direct | Exact answers, compressed | Median full response, direct → compressed |
| --- | ---: | ---: | ---: |
| Ordinary custom-action prompt | 1/4 | 1/4 | 23.41 s → 20.81 s |
| One decision and one record ID | 2/4 | 2/4 | 23.04 s → 20.37 s |
| Deterministic rule on verified fixture facts | 4/4 checked | 4/4 checked | Unmeasured |

The grammar improved the reply format. It did not fix either bad decision. The release gate failed. A model may explain the available choices, while explicit restrictions such as a denied approval or a hard budget can be checked separately before the app presents an action as eligible.

## What the two changes did

Headroom compressed only the synthetic attachment on Oracle. The study used the current EFFORT custom-action prompt builder and the same laptop Qwen3.5-2B Q4_K_M model in both paths. Both used fresh prompt processing. The clock includes the Oracle trip. The four cases changed either approval or the total cost while keeping the corresponding owner instruction fixed. No actions were executed.

The original prompt also asks for bullets. The unconstrained run sometimes gave multiple decisions. A second paired run allowed only DO, HOLD, or ASK followed by any two-digit record ID. The grammar had no access to the correct decision or ID. That makes it a check on reply shape and lets the model's decision be scored separately.

A separate parser compared the raw and compressed current record and its exact value. All four governing values survived. The parser caught four mutations that changed approval, superseded the current row, substituted the record ID, or introduced two current rows. On the checked fixture data, the small deterministic decision rule produced the expected output in all four cases. It used an independently supplied 80-dollar budget.

Lean 4.36.0 checked the rule that holds when approval is denied or required information is missing, permits an equal total, and refuses an over-budget total. Three rule mutations were rejected. These checks apply to already verified structured facts. They do not establish the model's ability to read arbitrary personal notes or validate a real record.

The experiment ran through the app's prompt builder and an isolated model server. It bypassed the installed app, its retry flow, and the actual attachment UI. Each table cell covers four cases. This is a small acceptance test, without an estimate of production latency or error rate.

## Recheck the artifacts

Run `python3 verify_facts.py .` from this directory to compare the [fixtures](fixtures.json) and the [compressed copies](oracle-independent-receipt.json). Run `lean Guard.lean` with Lean 4.36.0 to check the [decision rules](Guard.lean). The [measurement receipt](receipt.json) contains all sixteen observed replies.
