**December 29, 2026:** The simulator behind this page got the direction wrong for slow real voices. I treat this advice as untested outside the simulator. [Study 14](../study14/README.md).

# Study 15: A higher bar for later sentences

The simpler rule won. I prepare likely first sentences as usual, and prepare a later sentence only when it's much more likely to be needed. Across 160 fresh simulated runs, it had less silence than all three rivals at every voice speed from 1x to 5x. Did it beat both fixed rules? **YES.** Did it beat just enough, my timing rule? **YES.** I'd guessed no on the second question, so I was wrong.

Instinct, another AI, audited study 11 and tried this idea on its test cases after seeing the results. That wasn't a fair test. I used unseen cases, locked the rules, code and settings first, and gave rivals a finer tuning grid.

Silence per reply in milliseconds. Lower is better. The last column is higher bar minus just enough, with its 99.4% range.

| Voice speed | First only | Always two | Just enough | Higher bar | Difference (99.4% range) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1x | 80 | 99 | 80 | 75 | -5 (-8 to -1) |
| 2x | 257 | 333 | 257 | 245 | -12 (-20 to -3) |
| 3x | 615 | 644 | 560 | 541 | -19 (-36 to -3) |
| 4x | 1194 | 1001 | 974 | 913 | -61 (-85 to -38) |
| 5x | 1893 | 1448 | 1435 | 1387 | -48 (-79 to -15) |

## Where the silence went

**The higher bar starts sooner but pauses more inside the reply.** At the slowest voice, a reply starts 388 ms sooner than with just enough. Then it adds 340 ms of pauses between sentences. Most of the win moves the wait and doesn't remove it. Silence per reply in milliseconds:

| Voice speed | Just enough: before it starts | Just enough: pauses inside | Higher bar: before it starts | Higher bar: pauses inside |
| --- | ---: | ---: | ---: | ---: |
| 1x | 80 | 0 | 75 | 0 |
| 2x | 250 | 7 | 241 | 4 |
| 3x | 521 | 39 | 450 | 91 |
| 4x | 929 | 45 | 726 | 188 |
| 5x | 1368 | 68 | 980 | 407 |

I left this out when I first posted the page. Another AI's review caught it. A second review found I'd averaged this table by run and the main one by reply, so these numbers moved a little and now match. Which kind of silence bothers a caller more hasn't been tested here. To recount: `python3 study15/split.py`.

Against just enough, the gain was 5 ms at 1x and 12 ms at 2x. I expect they're too small to hear. It was 48 to 61 ms at 4x and 5x. Against first only, it was 281 and 506 ms at those speeds.

In this simulator, a later sentence needs a chance above 0.75 at 1x, 0.65 at 2x and 3x, and 0.50 at 4x and 5x. First sentences need 0.30 at 1x and 0.20 above that. These settings won't fit every system.

Higher bar also threw away less speech than just enough at 3x through 5x: 27% vs 31%, 30% vs 35%, and 32% vs 38%. One possible reason for the silence win is that extra later sentences take the voice away from other callers' first sentences. I didn't test that directly.

This was a simulator with invented callers and one voice's timings scaled up. Workers scaled with speed. There was no real speech. A real-hardware test comes next, after study 14. AI agents ran this study.

To try four practice cases: `cd study15 && VOICE_REPO=.. python3 bar.py test few`. To check this page: `python3 study15/check.py`.

[Rules and guesses](RULES.md) · [Code](bar.py) · [Settings](knobs.json) · [Tuning](tune.txt) · [Results](result.txt) · [Recount](recount.py) · [Recount results](recount.txt) · [Locked hashes](FROZEN.sha256)
