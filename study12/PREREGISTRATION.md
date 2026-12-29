# Study 12: a real voice that's slower than real time
Written December 28, 2026, after Study 11 (simulator) and a smoke test on the laptop (practice seeds 90 and 91), before either real run.

**Question.** With a voice that takes longer to make speech than to play it, does preparing "just enough" sentences beat preparing only the first one, and beat preparing whole replies? The rule for "just enough" comes from the published theorem, using this machine's own measured times. Nothing is tuned here.

**Setup.** Piper's high-quality lessac voice (checked by fingerprint), 3 one-thread workers, invented library callers, two free Kaggle processor machines. Each first times every sentence once with all workers busy. 2 callers at once if that takes 1.8 seconds or less per second of speech, otherwise 1.
Machine A: seeds 13000 to 13059. Machine B: seeds 13100 to 13159. Every seed runs all three ways, order rotated.

**Measure.** Silence the caller hears per reply beyond the opening clip, before the first sentence and between sentences. Whole seeds resampled 2,000 times inside each machine, machines pooled.
- **Q1:** just enough minus first only. Yes if the 95% range is below zero.
- **Q2:** just enough minus whole. Yes if the 95% range is below zero.
- **The new way wins** only if both are yes. If either range is entirely above zero, it loses to that one. Otherwise "can't tell" for that one.
- A machine that makes speech faster than 1.1 seconds per second isn't a slow-voice test and is left out.

**Simulator's guess, for this load and speed 2.2, one caller:** Q1 about -730 ms, Q2 about -120 ms (range +8 to -249 with 50 seeds, so Q2 may well be can't tell).
**Also reported:** wait for the first sentence alone, speech made, sentences prepared, each machine by itself.
**Stop rules.** One run each, no added or dropped seeds. A machine cut off by the time limit is scored only if at least 40 seeds are complete in all three ways, using the complete ones, and I say so.
