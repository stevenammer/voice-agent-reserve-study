**December 29, 2026:** My win for just enough over first sentence only didn't repeat at plain speed. I can't tell from [Study 14](../study14/README.md).

# Study 12: Does just enough help with a slower voice?

**YES, by the rules written before the run, but it's a modest win and not on every measure.** With a real voice a bit slower than real time, preparing just enough sentences cut silence per reply by 49 ms against first sentence only (range -90 to -9) and by 131 ms against whole replies (range -179 to -84).

The catch: the two machines disagreed about first sentence only. Machine A was +4 ms (range -46 to +57), a tie. Machine B was -102 ms (range -162 to -43). Against whole replies, both agreed: -144 and -118 ms.

## What happened

Silence is in milliseconds per reply. The last column is the silence level where the slowest 5% of replies start. Lower is better.

| Machine | Preparation | Silence per reply | Before reply | Inside reply | Slowest 5% start |
| --- | --- | ---: | ---: | ---: | ---: |
| A | Whole | 815 | 771 | 44 | 3,746 |
| A | First sentence | 668 | 241 | 426 | 2,566 |
| A | Just enough | 671 | 480 | 192 | 3,141 |
| B | Whole | 772 | 720 | 52 | 3,614 |
| B | First sentence | 756 | 259 | 497 | 2,726 |
| B | Just enough | 654 | 422 | 231 | 3,156 |

It's a trade. First sentence only starts sooner, at 241 and 259 ms against 480 and 422 ms, but leaves more gaps inside: 426 and 497 ms against 192 and 231 ms. The slowest 5% start at a lower number with first sentence only on both machines: 2,566 and 2,726 ms against 3,141 and 3,156 ms. That comparison was made after the run and wasn't in the rules.

## What just enough means

It's the fewest sentences to have ready so the rest, made one after another, arrive in time. It's worked out from each machine's own measured times. Across the possible replies, it called for 1.6 sentences on average.

There was no always-two-sentences arm, so this can't say it beats that simpler rule. In [Study 11](../study11/README.md)'s simulator, that simple rule was nearly as good. The voice took 1.21 and 1.15 seconds per second of speech, only slightly slow. The simulator's guess of -730 and -120 ms was for 2.2 with one caller, so this isn't a test of that guess.

## What to do

If your voice can't keep up with real time, don't prepare whole replies. Work out just enough if gaps mid-reply bother callers. First sentence only is still reasonable if starting fast matters most.

This used one voice, Piper lessac high, invented callers, two callers at a time and two machines of the same type. AI agents ran and reviewed it.

## Check the results

Run `python3 study12/check.py` from the repo root. It rebuilds the compressed data in a temporary folder, runs both scorers and checks the page. See the [rules](PREREGISTRATION.md), [results](result.txt) and [recount](recount.txt). `FROZEN.sha256` also lists the two filled-in run files, which aren't in the repo.
