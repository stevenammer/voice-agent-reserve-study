# Study 11: what if the voice is slow?
Written December 28, 2026, before any test seed was run. Simulator only.

**The open line.** The theorem file (scheduling-experiments, THEOREM.md) says: "If the condition fails (a voice that renders slower than real time), the first-sentence advantage should shrink or flip. Untested."

**Setup.** Study 9's simulator and measured Piper times, 10 callers, 3 workers. The voice is made slower by 1, 2, 3, 4 and 5 times. Piper takes about 0.35 s to make 1 s of speech, so that's about 0.35, 0.7, 1.05, 1.4 and 1.75. Workers go up by the same factor, so each stays equally busy and only the slowness changes.

**Three ways to prepare speech while the caller is still talking:**
- whole: the likeliest replies in full (Study 7's setting, 9).
- first: only first sentences (Study 7's setting, 0.06).
- just enough (new): straight from the theorem. For each likely reply, prepare the shortest opening after which the rest can be made in time while the opening plays. With a fast voice that's one sentence. With a slow voice it's more. One number, the safety margin, is chosen from 0, 0.5, 1 and 2 seconds on seeds 11000 to 11019, one margin for all speeds.

**Measure.** Silence the caller hears per reply beyond the opening clip: before the first sentence plus gaps between sentences. Lower is better. Test seeds 11100 to 11139, whole seeds resampled 2,000 times.

**P1, the theorem's prediction:** first minus whole rises from speed 1 to speed 5, and at speed 4 and 5 it is above zero with the 95% range above zero (first-only loses).
**P2, the new way:** at every speed, just enough minus the better of the other two has a 95% upper end under 20 ms, and at one speed or more it beats both with the range below zero.

**Not covered:** real hardware. If P2 holds, the next step is a real run with a slower Piper voice.
**Guess:** P1 yes. P2 yes, with the clear win at speeds 3 and 4.
