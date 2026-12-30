# Study 16: does keeping one voice worker free prevent the worst waits in a rush?

**No, not in this simulator.** All 42 comparisons set in advance came out "no". Keeping a worker free made long pauses more common, or did nothing.

## What a follow-up attack narrowed (read this with the result)
"A free worker makes things worse" leans on each worker having a fixed speed. When workers **share a processor** and the settings are retuned:

| Slowdown per busy neighbor | What the free worker did (points of calls with a long pause) |
| --- | --- |
| 25% | Still worse or no gain: +0.1 to +7.1 |
| 50% | No gain: -0.1 to +3.5 |
| 100% | A gain of about 1 point in two steady cases, about zero elsewhere |

**Read those rows as overload.** With sharing on, 33% to 97% of calls had a long pause even without a free worker (the "higher bar" setup). They don't show that a free worker is harmless at a load the system can carry.

So "worse" goes away with heavy sharing. A real gain (2 points or more) still never appeared. A new rush shape with 4 workers also gave "no" on all 12 comparisons.

## Main number: % of calls with a pause over 600 ms (3 workers, 1x voice; lower is better)
| Traffic | Whole replies | Same, one worker free | Higher bar | Same, one worker free | Free only in a rush | Drop weak guesses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Steady | 8.7 | 13.5 | 2.9 | 7.6 | 5.1 | 4.9 |
| Near capacity | 50.8 | 59.8 | 44.9 | 54.1 | 46.9 | 45.7 |
| Short rush | 31.2 | 39.2 | 24.7 | 32.5 | 26.6 | 25.4 |
| Long rush | 80.9 | 83.5 | 80.1 | 81.9 | 80.1 | 79.8 |

"Higher bar" means later sentences of a reply are only prepared early when they're likelier to be needed. It was the best single idea here, though in long rushes it barely mattered.

## Check it
    python3 check.py

Python standard library only, a few minutes. It recounts the table, the 42 verdicts and the attack rows from `results/`.

## What this page can't show
- Anything about real calls. Simulator, invented callers, one voice's measured sentence times, no phone line.
- `check.py` recounts saved per-run scores. It can't rerun the simulator, and it can't recheck wait times or the raw call data (129 MB, not included).
- Workers were changed one factor at a time, not every combination. Nothing interrupts a line being made.
- The long rush is plain overload: every setup leaves most calls with a long pause.
- One AI wrote the simulator, the rules and the attack.

`RULES.md` is as locked before the counted runs, including its one amendment.
