# Study 15: a higher bar for later sentences
Written December 29, 2026, 9 AM ET, before tuning or testing.

**Where it came from.** Another AI (Instinct) audited study 11 and tried a simpler rule after seeing the results. Prepare likely first sentences as usual. Prepare a later sentence only when it's much more likely to be needed. It did better than my rules on study 11's test cases. Those cases weren't fresh for that idea, so this is the fair test.

**The rule.** Score = chance a sentence is needed, minus the first-sentence cutoff, minus an extra bar if it isn't a first sentence. Make the highest score above zero.
**Rivals.** First sentence only, always two sentences, and just enough (works out the count from timing), all with study 11's own code.
**Tuning.** Seeds 11000 to 11039, at each speed. The rivals get a finer grid than before (0, 0.03, 0.06, 0.12, 0.2, 0.3, 0.45, 0.6). The new rule keeps the first-only cutoff and picks its extra bar from 0.05, 0.1, 0.2, 0.3, 0.45, 0.6.
**Test.** 160 seeds never used before, 15000 to 15159, once. Voice 1 to 5 times slower.
**Question 1. Does it beat both fixed rules?** Yes if at 3x, 4x and 5x its silence is lower than first-only and always-two with the 99.4% range below zero, and at 1x and 2x it's no more than 20 ms worse than either.
**Question 2. Does it beat just enough?** The same standard, against just enough.
**Advice.** If question 1 is yes and question 2 is yes, the higher bar replaces the advice. If only question 1 is yes, it's the simpler choice and I say how close the two are. If question 1 is no, the advice stays.
**Limits.** The same simulator, invented callers and one voice's timings scaled up. No real speech.
**Guess.** Question 1 yes. Question 2 no: it wins at 3x and 4x, but 5x is too close.
