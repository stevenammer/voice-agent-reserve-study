# Study 13: the same question as Study 10, on machines that are busy enough
Written December 29, 2026, before any Study 13 run.

**Why.** Study 10 asked whether preparing only the first sentence cuts the slowest waits. Ten callers didn't load either Kaggle machine: whole replies added 4 ms and 1 ms of extra wait, under the 5 ms bar set before the run. So it's unanswered. It says nothing for or against the idea.

**What's different.** Only the number of callers and the seeds. Each machine first runs whole replies on practice seeds 14900 to 14902 with 12, 14, 16, 18, 20, 22, 24, 27, then 30 callers, and stops at the first count where the average extra wait reaches 30 ms. That count is used for the whole test. First-sentence is never run while choosing, so the choice can't favor it. If no count gets there, 30 is used.
Same voice, same library versions, same public code at 1ddb630, 3 one-thread workers, no reserved worker, same settings (whole replies: 9 most likely; first sentence: 0.06). Those settings were tuned at 10 callers, so neither way is tuned for this load.
Machine A: seeds 13500 to 13529. Machine B: seeds 13600 to 13629. Every seed runs both ways, back to back, order alternating.

**Main question, unchanged.** Pool the turns. P95 of the time from the caller finishing to the first sentence with real content: first sentence minus whole reply. Whole seeds resampled 2,000 times within each machine.
- **Yes** if the 95% range is entirely below zero.
- **No** if it's entirely above zero, or the whole range is within 25 ms of zero.
- Otherwise **can't tell**.
- A machine under 5 ms of average extra wait in the real seeds is **not loaded enough** and is left out. If both are, it's unanswered again.
- If silence between sentences rises by more than 100 ms on average, a yes is reported as a trade.

**Also reported:** each machine alone, callers used, average extra wait, seeds each way, speech made. The two machines may end up with different caller counts, so the pooled number mixes loads.
**Limit known now:** choosing the load where whole replies start to struggle tests the idea where it should help most. A yes means "helps when the machine is this busy", not "helps always".
**Replies with nothing to say.** Some replies are only the opening clip. They have no first sentence with real content, so they're left out of the wait numbers. Study 10's scorer counted them by mistake. Leaving them out there gives 3.9 ms and 1.2 ms of extra wait, still under 5 ms, so it's still unanswered.
**Stop rules.** One run each, no added or dropped seeds. No new seed starts after 10.5 hours. A machine cut short is scored on its finished seeds, in order, if it has at least 20, and I say so. A crash is reported. A machine that fails before its first finished real episode may be restarted, with the reason written here.
**Guess:** yes, 40 to 150 ms.

**Checked before the run.** A second model read the code and found that it would crash above 14 callers, counted empty replies, printed a pooled number for machines that weren't busy, and had no time limit. All four were fixed before either real run. A two-seed practice run on the laptop (seeds 90 to 92, 16 callers) went through the run and the scorer.
