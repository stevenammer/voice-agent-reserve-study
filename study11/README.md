**December 29, 2026:** With a real slow voice, just enough lost to always two and to first sentence only. Don't follow this page's advice for slow voices. [Study 14](../study14/README.md).

December 29, 2026: A simpler rule beat this advice on fresh simulated cases in [Study 15](../study15/README.md).

# Study 11: How much speech should be ready?

**One sentence at the usual speed and at 2x slower, and two from about 4x slower.** A rule that works it out for each reply does a little better at 3x and 5x. At 4x it only tied always preparing two, so it failed the standard I set beforehand.

December 29, 2026: A real slower voice has now been tried in [Study 12](../study12/README.md).

The question: if a voice makes speech slower than it plays, how many sentences should be ready before the caller stops talking?

## The fairer test

AI agents ran two simulator rounds. In round 1, the rivals kept their old settings. Prediction 1 failed: preparing only the first sentence was clearly worse than whole replies at 5x, but not clearly at 4x. Prediction 2 passed: the new rule met its test against those rivals. A second AI reviewing the code pointed out that the rivals weren't tuned as fairly.

In round 2, every way was tuned at every speed. The test used 80 fresh seeds and stricter ranges to account for nine comparisons. The result was **NO**: the new rule didn't pass the fair-fight test. The table shows average silence per reply in milliseconds, including gaps between sentences. Lower is better.

| Voice speed | Whole reply | First sentence | Always two | Just enough | Just enough minus always two (99.4% range) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1x | 117 | 80 | 94 | 80 | -14 (-20 to -8) |
| 2x | 404 | 258 | 325 | 258 | -67 (-82 to -52) |
| 3x | 755 | 610 | 629 | 561 | -68 (-93 to -46) |
| 4x | 1150 | 1183 | 993 | 982 | -11 (-34 to +12) |
| 5x | 1551 | 1887 | 1437 | 1403 | -34 (-62 to -10) |

A negative difference favors just enough. At 4x the range includes zero, so the preregistered rule treats it as a tie. The timing rule uses facts the other ways don't: how long each sentence takes to make. It chooses how much of each likely reply to prepare using those times.

Here, 1x means the voice takes about 0.35 seconds to make one second of speech. At 2x through 5x that becomes about 0.7, 1.05, 1.4 and 1.75 seconds. The number of workers also scales up by the same factor. See [the original rules](RULES.md) and [round 2 rules](RULES2.md).

## What the proof covers

[Opening.lean](Opening.lean) proves that the rule's answer leaves no silence, nothing smaller does, and preparing one more sentence never hurts. It also proves that a queue delay of q is harmless exactly when every sentence has q to spare. The proof assumes the opening is ready when the caller stops and the rest is made one sentence after another. The shared simulator can break those assumptions, so the rule is an estimate there, not a guarantee.

Python and the proved rule agreed on 20,000 random replies. The check caught a planted bug on 2,197. The simulator uses invented library callers and one voice's timings scaled up. A real-hardware test with a slower voice ([Study 12](../study12/README.md)) has since run, but it has no always-two arm, so it can't establish whether the timing rule beats that fixed rule.

## Check the results

Run `python3 study11/check.py` from the repository root to recompute the round 2 table, ranges and verdict from the compressed data. The published scripts differ from the locked ones only in paths needed to run from a clone. [FROZEN.sha256](FROZEN.sha256) and [FROZEN2.sha256](FROZEN2.sha256) record what ran. The original outputs and compressed data for both rounds are included.
