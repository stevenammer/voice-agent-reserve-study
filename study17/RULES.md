# D21 / Study 17 rules. Written Dec 29, 2026 5:06 PM ET, before the pairs were written or anything was run.

**Question.** Is it better to keep changing the next line while the caller is still talking than to wait for the end, or to
prepare once at the first good guess?
**Arms.** wait (prepare at the detected end), once (prepare at the first guess, re-check at the end), keep (restart the
preparation whenever the guess changes). All get the same words at the same moment from the same rule-based reader
(interp.py, hash in interp.sha256, frozen before the pairs). None knows when the caller stops: each treats E seconds of
silence as the end (E = 0.5; also 0.3 and 0.8). If the caller resumes after a line started, the line is cut off and counted.
**Cases.** At least 60 pairs that start the same and end differently, written after the reader was frozen, each ending with
the reply it should get. They are not edited after the first run.
**Timing.** Made-up: each word takes 0.18 s + 0.03 s per letter (times 0.8-1.2), a "..." is a 0.3-1.4 s pause, words reach the
reader 0.2 s after they are spoken. Voice time per reply comes from a line fitted to the public study's measured sentence
times; also run 3x slower. Test seeds 31000-31019 (timing draws), never used while building (building uses seed 1).
**Score.** Main number: seconds from the caller's true end to the first word of the right reply, over utterances where the
reader's final answer is right (same set for all arms). Also wrong lines started, seconds of voice made and not used, and all
of these where the first guess was wrong. Differences paired by pair, 99% bootstrap over pairs.
**Yes** (keep beats another arm): main number at least 0.10 s lower, whole range below 0, and no more wrong lines started.
**No:** the range rules out a 0.10 s gain. **Can't tell:** anything else.
**Known limits now.** One AI wrote the reader and the pairs. Typed words, so no hearing errors. No real callers.
