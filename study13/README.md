# Studies 10 and 13: Does preparing the first sentence cut slow waits?

**CAN'T TELL.** On two free Kaggle processor machines with 22 callers each, preparing only the first sentence changed the slowest 5% of waits by +223 ms (95% range -25 to +494 ms). More means slower. The guess was 40 to 150 ms faster. The result leans the other way but doesn't settle it.

## Why two studies?

Study 10 used 10 callers. Neither machine was busy enough: whole replies added 3.75 and 1.13 ms of average extra wait, below the 5 ms bar, so the question was unanswered. Leaving out replies with no real sentence gives 3.88 and 1.17 ms, still below the bar.

For Study 13, each machine tried whole replies on practice seeds to choose its caller count. At 20 callers, average extra wait was about 16 and 20 ms. At 22, it was 179 and 150 ms. Both machines used 22 callers. First-sentence replies weren't used to choose the load.

## What happened

The table pools 60 seeds across both machines. Wait is from the caller finishing to the first sentence with real content. Lower wait and less silence are better.

| Preparation | p95 wait | Mean wait | Mean extra wait | Silence inside replies | Speech made |
| --- | ---: | ---: | ---: | ---: | ---: |
| Whole reply | 1486 ms | 827 ms | 145 ms | 51 ms | 18864 s |
| First sentence | 1709 ms | 862 ms | 180 ms | 73 ms | 18110 s |

First minus whole for machine A was +395 ms (range -62 to +888); for machine B it was +47 ms (range -41 to +141). Silence inside replies rose 22 ms (range 5 to 39), below the 100 ms bar for calling a win a trade.

After the fact, outside the rules, a recount found the slowest-5% wait lower with first sentence in 20 seeds, the same in 11 and higher in 29 of 60. The middle seed was 0. A few badly backed-up seeds drive the average: one was 3,061 ms worse. The scorer's 18 faster seeds includes replies with no real sentence in its per-seed count; the recount leaves them out. An early hint from Study 9, about 117 ms faster across 20 seeds on one laptop and found after the run, wasn't confirmed.

## What to do

Don't switch to first-sentence-only to fix slow waits on a busy machine. The bigger effect here was load: in practice, going from 20 to 22 callers raised average extra wait from about 16 to 20 ms to 150 to 179 ms. Limit callers per machine before tuning this. That's a suggestion from practice seeds, not a tested result.

This used one voice, invented callers and two machines of the same type. The load was chosen where whole replies start to struggle, and the settings were tuned at 10 callers. AI agents ran and reviewed it.

## Check the results

Run `python3 study13/check.py` from the repo root. It rebuilds the compressed data in a temporary folder, runs both scorers and checks the pages. See the [Study 10 rules](../study10/PREREGISTRATION.md), [Study 13 rules](PREREGISTRATION.md), [results](result.txt) and [recount](recount.txt). The run files are the same script with the machine name and seeds filled in. Each study's `FROZEN.sha256` also lists those two files, which aren't in the repo.
