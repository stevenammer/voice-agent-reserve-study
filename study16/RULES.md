# D20 / Study 16 rules. Written Dec 29, 2026 4:55 PM ET, before any counted run.

**Question.** In a rush, does keeping one voice worker free from guesses cut the calls that hit a long pause?

**Pause.** Silence the caller hears after the filler clip and before the reply, or between two sentences of a reply.
**Main number.** Share of calls with at least one pause over 600 ms. Lower is better.
**Also.** Wait before the reply (middle, 95th, 99th percentile over replies); seconds after rush arrivals stop until the last
over-600 ms pause ("clear time"); seconds of speech made and never played ("wasted").

**Setups.** r0-whole, r1-whole (prepare whole likely replies, top-k), r0-bar, r1-bar (Study 15 higher bar for later
sentences), adaptive (reserve 1 only while a rush detector fires), drop (no reserve; low-confidence guesses are dropped while
the detector fires). Needed sentences always go ahead of guesses, earliest deadline first. Nothing is interrupted.
Detector (live information only): render seconds of needed work that arrived in the last 5 s, divided by workers x 5.

**Equal tuning.** Each setup gets exactly 12 settings per configuration, tuned on seeds 20000-20005 pooled over all four
traffic kinds (a real system does not know the traffic ahead). Lowest main number wins; ties go to lower p95 wait.

**Configurations.** Base: 3 workers, voice 1x, normal replies (3 sentences). One thing changed at a time: 2 and 6 workers;
voice 2x and 4x slower; short (1 sentence) and long (4 sentences) replies.
**Traffic.** Levels are set from measured work, not guessed: L = calls per second at which needed speech alone fills all
workers (workers / mean needed render seconds per call). steady = 0.35 L, near = 0.8 L, short rush = steady plus 3 L for 10 s,
long rush = steady plus 1.5 L for 60 s. Calls have 4-8 turns. Run is 200 s of arrivals; rush starts at 60 s.

**Test.** Seeds 21000-21029, never used in tuning. Each setup sees the same callers. Differences are paired by seed, 99%
bootstrap range (10,000 draws).
**Primary comparisons** (short rush and long rush, every configuration): r1-whole vs r0-whole, r1-bar vs r0-bar,
adaptive vs r0-bar.
- **Yes:** main number at least 2 points lower and the whole range below 0.
- **No:** the range rules out a 2-point gain (its low end is above -2 points).
- **Can't tell:** anything else.
**Secondary (not part of yes/no):** base configuration again with workers that share a processor (each busy neighbor slows a
render by 50%), with the same settings. This is there because Study 14 showed fixed-speed workers got a direction wrong.
**Limits known now.** Simulator, invented callers, one voice's measured sentence times. No real speech or phone line.
**Guess.** Reserve helps the short rush a little and hurts long waits elsewhere; the higher bar matters more than the reserve.

**Amendment 1, 4:55 PM ET, before any tuning or test run.** Smoke tests and a level check on separate
calibration seeds (19100-19139, calib.py) showed runs are fast and that 4x slower voice leaves about 95% of calls paused
whatever is done. So: voice speeds are 1.5x and 2.5x slower instead of 2x and 4x; tuning seeds are 20000-20039 and test
seeds 21000-21099. Nothing else changes. A no-guessing run is shown for reference only.
