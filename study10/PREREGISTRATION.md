# Study 10: does speaking the first sentence early cut the slowest waits?
Written December 28, 2026, before any study 10 run.

**The lead.** In Study 9 (20 seeds, one laptop), the slowest 5% of replies came about 117 ms sooner when only the first sentence was prepared early instead of the whole reply. That was found after the run, and Study 8's planned test of the average wait was inconclusive. The repo's follow-up says a fresh run with the 95th percentile chosen in advance is the test.

**This run.** Real Piper speech (same voice file, checked by fingerprint, same library versions), 3 one-thread workers, 10 scripted callers at once to an invented library help line. Two free Kaggle processor machines, not the laptop, so this also asks whether the result travels. Same code as Study 9 from the public repo at 1ddb630, no reserved worker, same tuned settings (whole replies: 9 most likely; first sentence: 0.06).
Machine A: seeds 10100 to 10129. Machine B: seeds 10200 to 10229. Each seed runs both ways, back to back, and the order alternates.

**Main question.** Pool the turns from both machines. P95 of the time from the caller finishing to the first sentence with real content: first sentence minus whole reply. Whole seeds are resampled 2,000 times, within each machine.
- **Yes** if the 95% range is entirely below zero.
- **No** if it's entirely above zero, or the whole range sits within 25 ms of zero.
- Otherwise **can't tell**.

**Also reported, no pass or fail:** the same number for each machine, the average extra wait, how many seeds went each way, silence inside replies (first sentence could trade a faster start for a gap in the middle), and how much speech was made and thrown away.

**A win isn't a win if** the average silence inside replies rises by more than 100 ms. Then I report a trade, not an improvement.

**Stop rules.** One run per machine. No added seeds and no dropped ones. A crash is reported; a machine that fails before its first finished episode may be restarted, with the reason written here.
**Guess:** yes, 60 to 120 ms, smaller than on the laptop if these machines are faster.

**Added after a two-seed smoke test on the laptop at 6 callers (practice seeds 90 and 91), before either real run.** At 6 callers nobody waited at all, so both ways tied exactly. If the average extra wait with whole replies is under 5 ms on a machine, that machine wasn't busy enough to test the idea. It's then reported as **not loaded enough** and says nothing either way. If that's true of both, the main question is unanswered, not "no".

**Scorer fixed December 28, 11 PM, while both runs were going and before any result was opened** (found by a second model reading the code): the "not loaded enough" rule is now checked first, a machine that wasn't loaded is left out of the pooled number, the scorer refuses anything but the planned seeds once each, and "silence inside replies" now means only the gaps between sentences (the raw field also counts the wait before the first one). The main question, the number and the bars are the same.
